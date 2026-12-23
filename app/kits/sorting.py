"""Works out which kit each thing on a list belongs in, or what new kit to make
for it. Rules and word lists, no service to ask: the same list and the same
kits always give the same answer, and each answer says why.

An item is held against a kit three ways: whether the kit has it, or something
named like it; whether the kit is named for that kind of thing; and how much of
the kit is that kind already. The kinds are in config/kit_topics.yaml, and the
starter kits' items are examples of them. What fits no kit well enough goes to a
new kit named for its kind, and a kind with too little for a kit of its own goes
to the wider kind it is within.
"""
from __future__ import annotations

import math
import re
import unicodedata
from collections import Counter , defaultdict
from functools import cache
from typing import Any

import msgspec
import yaml

from app.core.assets import CODE_ROOT
from app.core.db import Record
from app.kits import templates

TOPICS_FILE = CODE_ROOT / "config" / "kit_topics.yaml"

SAME_ITEM = "same_item"
SIMILAR_ITEM = "similar_item"
KIT_TOPIC = "kit_topic"
NEW_KIT = "new_kit"
NO_MATCH = "no_match"

# The new kit for what no rule knows.
OTHER_NAME = "Other supplies"

# How much each sign is worth. PLACE is enough to go into a kit; SURE, with
# nothing else within LEAD of it, is enough not to ask anyone to look.
SAME_WORTH = 3.0
SIMILAR_WORTH = 1.2
NAMED_WORTH = 1.0
WIDER_WORTH = 0.65
SHARE_WORTH = 0.8
WORD_WORTH = 0.4
PLACE = 0.6
SURE = 1.0
LEAD = 0.25
# Names less alike than this say nothing about each other.
ALIKE = 0.6
EXAMPLE_ALIKE = 0.75
# A new kit of fewer goes to the wider kind.
NEW_KIT_MIN = 3

# Words about the package or the shop, not the thing.
NOISE = frozenset( (
	"a an and the of for with in on to by or from per each assorted size sized small medium large extra mini new brand value premium "
	"count ct pack pk pc piece box bottle bag tube roll pair case set kit oz ounce fl ml mg g lb inch in cm mm ft x total bulk individually "
	"wrapped color white black blue red green first aid supply use home travel"
).split() )


class Topic( msgspec.Struct , kw_only=True , forbid_unknown_fields=True ):
	id: str
	name: str
	within: str = ""
	kit_words: list[ str ]
	words: list[ str ]
	starters: list[ str ] = []
	categories: list[ str ] = []


class Placement( msgspec.Struct , kw_only=True ):
	"""Where one item goes: a kit there is, or a new one by name."""

	kit_id: str | None = None
	new_kit: str = ""
	reason: str
	like: str = ""
	sure: bool = False
	in_kits: list[ str ] = []


def _stem( word: str ) -> str:
	"""One spelling for singular and plural. It need not be a real word, only
	the same one both times."""
	if len( word ) > 4 and word.endswith( "ies" ):
		return word[ :-3 ] + "y"
	if len( word ) > 4 and word.endswith( ( "ches" , "shes" , "xes" , "sses" ) ):
		return word[ :-2 ]
	return word[ :-1 ] if len( word ) > 3 and word.endswith( "s" ) and not word.endswith( ( "ss" , "us" , "is" ) ) else word


@cache
def _stop() -> frozenset[ str ]:
	return frozenset( _stem( word ) for word in NOISE )


def words_of( text: str ) -> list[ str ]:
	flat = unicodedata.normalize( "NFKD" , text ).encode( "ascii" , "ignore" ).decode().lower().replace( "'s" , "" ).replace( "'" , "" )
	return [ _stem( word ) for word in re.findall( r"[a-z0-9]+" , flat ) ]


def _telling( words: list[ str ] ) -> frozenset[ str ]:
	"""The words that say what a thing is."""
	return frozenset( word for word in words if word not in _stop() and not word[ 0 ].isdigit() )


def _hits( words: list[ str ] , phrases: dict[ tuple[ str , ...] , list[ int ] ] ) -> Counter[ int ]:
	"""How strongly a text is about each topic, by the topic's place in the
	file. A phrase of two words is worth three of one."""
	found: Counter[ int ] = Counter()
	seen: set[ tuple[ str , ...] ] = set()
	for size in ( 1 , 2 , 3 ):
		for start in range( len( words ) - size + 1 ):
			phrase = tuple( words[ start:start + size ] )
			if phrase in phrases and phrase not in seen:
				seen.add( phrase )
				for topic in phrases[ phrase ]:
					found[ topic ] += 2 * size - 1
	return found


class _Names:
	"""Finds the names most like another, by the words they share. A word in
	few of the names counts for more."""

	def __init__( self , names: list[ frozenset[ str ] ] ) -> None:
		self._names = names
		self._with: defaultdict[ str , list[ int ] ] = defaultdict( list )
		for index , words in enumerate( names ):
			for word in words:
				self._with[ word ].append( index )

	def _weight( self , words: frozenset[ str ] ) -> float:
		return sum( self._worth( word ) for word in words )

	def _worth( self , word: str ) -> float:
		return 1.0 + math.log( ( 1 + len( self._names ) ) / ( 1 + len( self._with.get( word , () ) ) ) )

	def alike( self , words: frozenset[ str ] ) -> dict[ int , float ]:
		"""0 to 1 for each name sharing a word. A shop's title is long and a
		kit's own names are short, so mostly how much of the shorter is in the
		longer."""
		shared: defaultdict[ int , float ] = defaultdict( float )
		for word in words:
			for index in self._with.get( word , () ):
				shared[ index ] += self._worth( word )
		mine = self._weight( words )
		answers = {}
		for index , both in shared.items():
			theirs = self._weight( self._names[ index ] )
			answers[ index ] = 0.75 * both / min( mine , theirs ) + 0.25 * both / max( mine , theirs )
		return answers


class _Topics:
	"""kit_topics.yaml, ready to match against."""

	def __init__( self ) -> None:
		self.all = msgspec.convert( yaml.safe_load( TOPICS_FILE.read_bytes() ) , list[ Topic ] )
		place = { topic.id: index for index , topic in enumerate( self.all ) }
		if len( place ) != len( self.all ):
			raise RuntimeError( f"{TOPICS_FILE} has two topics with one id" )
		self.within: list[ int | None ] = [ place[ topic.within ] if topic.within else None for topic in self.all ]
		self.item_words = self._phrases( [ topic.words for topic in self.all ] )
		self.kit_words = self._phrases( [ topic.kit_words for topic in self.all ] )
		self._read_examples()

	@staticmethod
	def _phrases( lists: list[ list[ str ] ] ) -> dict[ tuple[ str , ...] , list[ int ] ]:
		phrases: defaultdict[ tuple[ str , ...] , list[ int ] ] = defaultdict( list )
		for index , texts in enumerate( lists ):
			for phrase in dict.fromkeys( tuple( words_of( text ) ) for text in texts ):
				phrases[ phrase ].append( index )
		return dict( phrases )

	def _read_examples( self ) -> None:
		starters = templates.all_templates()
		known = { starter.id for starter in starters }
		categories = { item.category for starter in starters for item in starter.items }
		for topic in self.all:
			if missing := ( set( topic.starters ) - known ) | ( set( topic.categories ) - categories ):
				raise RuntimeError( f"{TOPICS_FILE}: {topic.id} names {sorted( missing )}, not in the starter kits" )
		by_starter = { starter: index for index , topic in enumerate( self.all ) for starter in topic.starters }
		by_category = { category: index for index , topic in enumerate( self.all ) for category in topic.categories }
		homes: defaultdict[ str , set[ str ] ] = defaultdict( set )
		kind: dict[ str , str ] = {}
		for starter in starters:
			for item in starter.items:
				homes[ item.name ].add( starter.id )
				kind[ item.name ] = item.category
		names , self._example_topics = [] , []
		for name , within in homes.items():
			topic_index = by_starter.get( next( iter( within ) ) ) if len( within ) == 1 else None
			topic_index = by_category.get( kind[ name ] ) if topic_index is None else topic_index
			words = _telling( words_of( name ) )
			if topic_index is not None and words:
				names.append( words )
				self._example_topics.append( topic_index )
		self._examples = _Names( names )

	def of_item( self , name: str , category: str = "" ) -> int | None:
		"""The kind of thing an item is."""
		words = words_of( name )
		found = _hits( words , self.item_words )
		examples = self._examples.alike( _telling( words ) )
		if examples:
			best = max( examples , key=lambda index: ( examples[ index ] , -index ) )
			if examples[ best ] >= EXAMPLE_ALIKE:
				found[ self._example_topics[ best ] ] += 2
		# What the list files it under says something, but less than its name.
		for topic in _hits( words_of( category ) , self.item_words ).keys() | _hits( words_of( category ) , self.kit_words ).keys():
			found[ topic ] += 1
		return min( found , key=lambda topic: ( -found[ topic ] , topic ) ) if found else None

	def wider( self , topic: int ) -> list[ int ]:
		found = []
		above = self.within[ topic ]
		while above is not None:
			found.append( above )
			above = self.within[ above ]
		return found


@cache
def topics() -> _Topics:
	return _Topics()


class _KitSigns:
	"""What a kit says about what belongs in it."""

	def __init__( self , kit: Record , items: list[ Record ] ) -> None:
		known = topics()
		title = words_of( f"{kit[ 'name' ]} {kit[ 'situation' ]}" )
		self.named = set( _hits( title , known.kit_words ) )
		self.words = _telling( title )
		kinds = Counter( topic for item in items if ( topic := known.of_item( item[ "name" ] , item[ "category" ] ) ) is not None )
		self.share = { topic: count / len( items ) for topic , count in kinds.items() }

	def fit( self , topic: int | None , words: frozenset[ str ] ) -> float:
		score = WORD_WORTH if self.words & words else 0.0
		if topic is None:
			return score
		if topic in self.named:
			score += NAMED_WORTH
		elif self.named.intersection( topics().wider( topic ) ):
			score += WIDER_WORTH
		return score + SHARE_WORTH * self.share.get( topic , 0.0 )


def sort_items( wanted: list[ dict[ str , Any ] ] , kits: list[ tuple[ Record , list[ Record ] ] ] ) -> list[ Placement ]:
	"""A place for each of wanted (name, category, asin), in order. kits are
	the ones to sort into, each with its items."""
	known = topics()
	signs = [ _KitSigns( kit , items ) for kit , items in kits ]
	owners = [ ( index , item[ "name" ] ) for index , ( _ , items ) in enumerate( kits ) for item in items ]
	names = _Names( [ _telling( words_of( name ) ) for _ , name in owners ] )
	same_name: defaultdict[ str , set[ int ] ] = defaultdict( set )
	same_asin: defaultdict[ str , dict[ int , str ] ] = defaultdict( dict )
	for index , ( _ , items ) in enumerate( kits ):
		for item in items:
			same_name[ item[ "name" ].strip().lower() ].add( index )
			if item[ "asin" ]:
				same_asin[ item[ "asin" ].upper() ][ index ] = item[ "name" ]

	placed: list[ Placement ] = []
	homeless: defaultdict[ int , list[ int ] ] = defaultdict( list )
	for each in wanted:
		words = _telling( words_of( each[ "name" ] ) )
		topic = known.of_item( each[ "name" ] , each[ "category" ] )
		by_asin = same_asin.get( each[ "asin" ].upper() , {} ) if each[ "asin" ] else {}
		have = same_name.get( each[ "name" ].strip().lower() , set() ) | by_asin.keys()
		nearest: dict[ int , tuple[ float , str ] ] = {}
		for where , alike in names.alike( words ).items():
			index , name = owners[ where ]
			if alike >= ALIKE and alike > nearest.get( index , ( 0.0 , "" ) )[ 0 ]:
				nearest[ index ] = ( alike , name )
		scores = []
		for index , sign in enumerate( signs ):
			likeness = SAME_WORTH if index in have else SIMILAR_WORTH * nearest.get( index , ( 0.0 , "" ) )[ 0 ]
			scores.append( likeness + sign.fit( topic , words ) )
		# Two kits that fit about as well: the fuller one.
		order = sorted( range( len( scores ) ) , key=lambda index: ( -round( scores[ index ] , 1 ) , -len( kits[ index ][ 1 ] ) ) )
		in_kits = [ kits[ index ][ 0 ][ "id" ] for index in sorted( have ) ]
		if order and scores[ order[ 0 ] ] >= PLACE:
			best = order[ 0 ]
			lead = scores[ best ] - ( scores[ order[ 1 ] ] if len( order ) > 1 else 0.0 )
			placed.append( Placement(
				kit_id=kits[ best ][ 0 ][ "id" ] ,
				reason=SAME_ITEM if best in have else SIMILAR_ITEM if best in nearest else KIT_TOPIC ,
				like=by_asin.get( best , each[ "name" ].strip() ) if best in have else nearest.get( best , ( 0.0 , "" ) )[ 1 ] ,
				sure=scores[ best ] >= SURE and lead >= LEAD ,
				in_kits=in_kits ,
			) )
			continue
		if topic is None:
			placed.append( Placement( new_kit=OTHER_NAME , reason=NO_MATCH , in_kits=in_kits ) )
			continue
		homeless[ topic ].append( len( placed ) )
		placed.append( Placement( reason=NEW_KIT , sure=True , in_kits=in_kits ) )

	# A wider kind may itself end up too small, so go round until nothing moves.
	moved = True
	while moved:
		moved = False
		for topic in list( homeless ):
			above = known.within[ topic ]
			if above is not None and len( homeless[ topic ] ) < NEW_KIT_MIN:
				homeless[ above ].extend( homeless.pop( topic ) )
				moved = True
	for topic , rows in homeless.items():
		for row in rows:
			placed[ row ].new_kit = known.all[ topic ].name
	return placed
