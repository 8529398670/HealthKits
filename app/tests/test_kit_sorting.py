"""Sorting an import into kits, and moving an item to another one."""
from __future__ import annotations

import unittest
from typing import Any

from app.kits import sorting , templates
from app.models import kit_shares , kits
from app.tests.route_support import RoutesTestCase


def kit( kit_id: str , name: str , starter: str = "" , situation: str = "" ) -> tuple[ dict[ str , Any ] , list[ dict[ str , Any ] ] ]:
	items = [ kits.new_item( templates.item_fields( item ) ) for item in templates.find( starter ).items ] if starter else []
	return { "id": kit_id , "name": name , "situation": situation } , items


def sort( names: list[ str ] , *into: Any ) -> list[ sorting.Placement ]:
	return sorting.sort_items( [ { "name": name , "category": "" , "asin": "" } for name in names ] , list( into ) )


class SortingTest( unittest.TestCase ):
	def test_topics_file( self ) -> None:
		known = sorting.topics()
		for index in range( len( known.all ) ):
			self.assertNotIn( index , known.wider( index ) )
		self.assertNotIn( sorting.OTHER_NAME , [ topic.name for topic in known.all ] )

	def test_goes_to_the_kit_that_fits( self ) -> None:
		into = [ kit( "aid" , "Home first aid kit" , "first-aid-home" ) , kit( "sugar" , "Diabetes" ) , kit( "car" , "Car" ) ]
		found = sort( [ "Neosporin Antibiotic Ointment, 1 oz" , "OneTouch Verio Test Strips" , "Jumper Cables 20 ft" , "tweezers" ] , *into )
		self.assertEqual( [ place.kit_id for place in found ] , [ "aid" , "sugar" , "car" , "aid" ] )
		self.assertEqual( ( found[ 3 ].reason , found[ 3 ].in_kits ) , ( sorting.SAME_ITEM , [ "aid" ] ) )

	def test_new_kits( self ) -> None:
		floss = [ "Dental Floss" , "Colgate Toothpaste" , "Soft toothbrush" ]
		self.assertEqual( { place.new_kit for place in sort( floss ) } , { "Dental supplies" } )
		# Too little for a kit of its own.
		self.assertEqual( sort( floss[ :1 ] )[ 0 ].new_kit , "Hygiene supplies" )
		unknown = sort( [ "Cast iron skillet" ] , kit( "aid" , "First aid" ) )[ 0 ]
		self.assertEqual( ( unknown.new_kit , unknown.reason , unknown.sure ) , ( sorting.OTHER_NAME , sorting.NO_MATCH , False ) )

	def test_names_without_words( self ) -> None:
		self.assertEqual( [ place.new_kit for place in sort( [ "12" , "包帯" , "The" ] , kit( "x" , "X" , "burns" ) ) ] , [ sorting.OTHER_NAME ] * 3 )


class SortRoutesTest( RoutesTestCase ):
	def make( self , owner: Any , name: str , *names: str ) -> dict[ str , Any ]:
		return kits.create_kit( self.store , owner.id , { "name": name } , [ kits.new_item( { "name": each } ) for each in names ] )

	def test_sorts_only_into_kits_that_may_be_changed( self ) -> None:
		theirs = self.make( self.owner , "Diabetes" , "Insulin" )
		self.assertEqual( self.sort_one( "Insulin" )[ "kit_id" ] , None )
		kit_shares.share_kit( self.store , theirs , self.user.id , "view" )
		self.assertEqual( self.sort_one( "Insulin" )[ "kit_id" ] , None )
		kit_shares.share_kit( self.store , theirs , self.user.id , "edit" )
		found = self.sort_one( "Insulin" )
		self.assertEqual( ( found[ "kit_id" ] , found[ "kit_name" ] , found[ "reason" ] ) , ( theirs[ "id" ] , "Diabetes" , "same_item" ) )

	def sort_one( self , name: str ) -> dict[ str , Any ]:
		status , reply = self.send( self.sign_in( self.user.id ) , "/api/import/sort" , items=[ { "name": name } ] )
		self.assertEqual( status , 200 , reply )
		return reply[ "items" ][ 0 ]

	def test_move( self ) -> None:
		client = self.sign_in( self.user.id )
		one , two , other = self.make( self.user , "One" , "Gauze" ) , self.make( self.user , "Two" ) , self.make( self.owner , "Other" )
		item_id = one[ "items" ][ 0 ][ "id" ]
		path = f"/api/kits/{one[ 'id' ]}/items/{item_id}"
		self.send( client , path + "/restock" , lots=[ { "qty": 2 , "expires_on": "2030-01-01" } ] )
		self.assertEqual( self.send( client , path + "/move" , to_kit_id=other[ "id" ] )[ 0 ] , 404 )
		status , reply = self.send( client , path + "/move" , to_kit_id=two[ "id" ] )
		self.assertEqual( ( status , reply[ "item" ][ "id" ] , reply[ "item" ][ "usable_qty" ] ) , ( 200 , item_id , 2 ) )
		self.assertEqual( kits.get_kit( self.store , one[ "id" ] )[ "items" ] , [] )
		self.assertEqual( len( kits.get_kit( self.store , two[ "id" ] )[ "items" ][ 0 ][ "history" ] ) , 1 )
		self.assertEqual( self.send( client , path + "/move" , to_kit_id=two[ "id" ] )[ 0 ] , 404 )


if __name__ == "__main__":
	unittest.main()
