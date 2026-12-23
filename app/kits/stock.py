"""The stock rules: what is usable, how fast it goes, when it runs out, and
when to buy more. Pure functions over an item's record, with today passed in,
so the dashboard, the reorder list, the calendar and the MCP tools agree.

An item holds lots, a quantity each with its own expiration date. A lot is
good through the date printed on it, and expired the day after.
"""
from __future__ import annotations

import math
import re
from datetime import date , datetime , timedelta
from typing import Any

Item = dict[ str , Any ]
Lot = dict[ str , Any ]

# History entries, by what they did to the stock.
USED = "used"
RESTOCKED = "restocked"
DISCARDED = "discarded"
CORRECTED = "corrected"

# Stock with this long left counts as about to go, for reordering.
SOON_DAYS = 30
# The furthest ahead an expiration is mentioned at all.
HORIZON_DAYS = 90
# Room on top of an item's own delivery time.
SAFETY_DAYS = 7
# How far back a use rate is learned from, and how much it takes.
RATE_WINDOW_DAYS = 180
RATE_MIN_USES = 2
RATE_MIN_DAYS = 14
# Further out than this, a run-out date says nothing.
FAR_DAYS = 3650

# An item's one status, worst first.
STATUS_EXPIRED = "expired"
STATUS_OUT = "out"
STATUS_LOW = "low"
STATUS_EXPIRING = "expiring"
STATUS_ON_ORDER = "on_order"
STATUS_DATE_MISSING = "date_missing"
STATUS_EXPIRING_LATER = "expiring_later"
STATUS_OK = "ok"

# Why an item is on the reorder list.
REASON_LOW = "low"
REASON_RUNS_OUT = "runs_out"
REASON_EXPIRING = "expiring"


def tidy( quantity: float ) -> float:
	"""A quantity to two decimals: adding and taking tenths must not leave
	0.30000000000000004 behind."""
	return round( float( quantity ) , 2 )


def lot_date( lot: Lot ) -> date | None:
	value = lot.get( "expires_on" )
	return date.fromisoformat( value ) if value else None


def lot_expired( lot: Lot , today: date ) -> bool:
	expires = lot_date( lot )
	return expires is not None and expires < today


def total( lots: list[ Lot ] ) -> float:
	return tidy( sum( lot[ "qty" ] for lot in lots ) )


def usable( item: Item , today: date ) -> float:
	return total( [ lot for lot in item[ "lots" ] if not lot_expired( lot , today ) ] )


def expired( item: Item , today: date ) -> float:
	return total( [ lot for lot in item[ "lots" ] if lot_expired( lot , today ) ] )


def in_order( lots: list[ Lot ] ) -> list[ Lot ]:
	"""Earliest expiration first, and what has no date last."""
	return sorted( lots , key=lambda lot: lot.get( "expires_on" ) or "9999-12-31" )


def take( lots: list[ Lot ] , quantity: float , today: date ) -> list[ Lot ]:
	"""What is left after using quantity: from the lot that expires soonest,
	and from expired ones only once the good stock is gone. The caller has
	checked there is enough in all."""
	good = in_order( [ lot for lot in lots if not lot_expired( lot , today ) ] )
	bad = in_order( [ lot for lot in lots if lot_expired( lot , today ) ] )
	left = tidy( quantity )
	kept: list[ Lot ] = []
	for lot in good + bad:
		used = min( lot[ "qty" ] , left )
		left = tidy( left - used )
		remaining = tidy( lot[ "qty" ] - used )
		if remaining > 0:
			kept.append( { **lot , "qty": remaining } )
	return in_order( kept )


def day_of( moment: str ) -> date:
	return datetime.fromisoformat( moment ).date()


def use_rate( item: Item , today: date ) -> tuple[ float | None , str ]:
	"""How much is used per day, and where that came from: "manual",
	"learned", or "none" when there is not enough history to say. Only uses
	count: throwing out an expired box says nothing about how fast it goes."""
	manual = item.get( "manual_rate" )
	if manual:
		return manual[ "qty" ] / manual[ "days" ] , "manual"
	window = today - timedelta( days=RATE_WINDOW_DAYS )
	uses = [ entry for entry in item[ "history" ] if entry[ "kind" ] == USED and day_of( entry[ "at" ] ) >= window ]
	if len( uses ) < RATE_MIN_USES:
		return None , "none"
	first = min( day_of( entry[ "at" ] ) for entry in uses )
	if ( today - first ).days < RATE_MIN_DAYS:
		return None , "none"
	# Counted over the time the item was watched, not from its first use, or a
	# long quiet stretch before it would be forgotten. Where old entries were
	# dropped, the oldest one kept is as far back as the count goes.
	watched = min( day_of( item[ "created_at" ] ) , first )
	if item.get( "history_trimmed" ):
		watched = min( day_of( entry[ "at" ] ) for entry in item[ "history" ] )
	start = max( watched , window )
	return sum( entry[ "qty" ] for entry in uses ) / max( ( today - start ).days , 1 ) , "learned"


def runs_out_on( item: Item , rate: float | None , today: date ) -> date | None:
	"""The day the good stock is gone at this rate, using the lot that expires
	soonest first. A lot stops counting the day after its date, so stock that
	expires before anyone gets to it does not push the day out."""
	if not rate or rate <= 0:
		return None
	clock = 0.0
	for lot in in_order( [ lot for lot in item[ "lots" ] if not lot_expired( lot , today ) ] ):
		end = clock + lot[ "qty" ] / rate
		expires = lot_date( lot )
		if expires is not None:
			end = min( end , float( ( expires - today ).days + 1 ) )
		clock = max( clock , end )
	# A hair over, so 10 used at 1 a day is day 10 and not 9.999.
	days = math.floor( clock + 1e-6 )
	return today + timedelta( days=days ) if days <= FAR_DAYS else None


def reorder_level( item: Item ) -> float:
	"""At or below this, it is time to buy: the item's own number, or half its
	target, rounded down."""
	level = item.get( "reorder_at" )
	return float( level ) if level is not None else float( math.floor( item[ "target_qty" ] / 2 ) )


def lasting( item: Item , today: date ) -> float:
	"""The good stock that is still good SOON_DAYS from now."""
	return usable( item , today + timedelta( days=SOON_DAYS ) )


def reorder_reasons( item: Item , today: date ) -> list[ str ]:
	"""Why to buy more now; empty when there is no need. An item with neither
	a target nor a reorder level is only being kept track of."""
	if item[ "target_qty" ] <= 0 and item.get( "reorder_at" ) is None:
		return []
	level = reorder_level( item )
	reasons: list[ str ] = []
	if usable( item , today ) <= level:
		reasons.append( REASON_LOW )
	rate , _ = use_rate( item , today )
	out = runs_out_on( item , rate , today )
	if REASON_LOW not in reasons and out is not None and ( out - today ).days <= item[ "lead_days" ] + SAFETY_DAYS:
		reasons.append( REASON_RUNS_OUT )
	if REASON_LOW not in reasons and lasting( item , today ) <= level:
		reasons.append( REASON_EXPIRING )
	return reasons


def needed( item: Item , today: date ) -> float:
	"""How many it is short: back up to the target, not counting what expires
	within SOON_DAYS."""
	need = tidy( item[ "target_qty" ] - lasting( item , today ) )
	return need if need > 0 else 1.0


def in_packs( need: float , pack: float ) -> float:
	return tidy( math.ceil( need / pack - 1e-9 ) * pack )


def suggested( item: Item , today: date ) -> float:
	"""How much to buy: what it is short, in whole packs."""
	return in_packs( needed( item , today ) , item.get( "pack_size" ) or 1 )


AMAZON_PRODUCT = re.compile( r"^https?://(?:[\w-]+\.)?amazon\.[a-z.]+(?::\d+)?/(?:[^/?#]+/)?(?:dp|gp/product|gp/aw/d)/([A-Z0-9]{10})(?:[/?#]|$)" , re.IGNORECASE )


def product_of( item: Item ) -> str:
	"""What says which product an item is: Amazon's number, or else the address
	it is bought at. Empty when nothing does."""
	if item[ "asin" ]:
		return item[ "asin" ].upper()
	found = AMAZON_PRODUCT.match( item[ "url" ] )
	return found[ 1 ].upper() if found else item[ "url" ].rstrip( "/" )


def same_things( rows: list[ Item ] ) -> list[ list[ Item ] ]:
	"""Rows that are the same thing to buy, together: the same product, or the
	same name where one of the two does not say which product it is. Two
	products that share a name stay apart. In the order the first of each came."""
	names = [ " ".join( row[ "name" ].lower().split() ) for row in rows ]
	products = [ product_of( row ) for row in rows ]
	named: dict[ str , str ] = {}
	for name , product in zip( names , products , strict=True ):
		if product:
			named.setdefault( name , product )
	groups: dict[ tuple[ str , str ] , list[ Item ] ] = {}
	for row , name , product in zip( rows , names , products , strict=True ):
		product = product or named.get( name , "" )
		groups.setdefault( ( "product" , product ) if product else ( "name" , name ) , [] ).append( row )
	return list( groups.values() )


def to_buy( rows: list[ Item ] ) -> tuple[ float , float | None ]:
	"""(how many to buy, what it costs) for the viewed rows of one thing counted
	in one unit. Packs all the same size are shared, so two kits short 3 each
	need one pack of 10 and not two."""
	packs = { row[ "pack_size" ] for row in rows }
	qty = in_packs( sum( row[ "needed_qty" ] for row in rows ) , packs.pop() ) if len( packs ) == 1 else tidy( sum( row[ "suggested_qty" ] for row in rows ) )
	priced = next( ( row for row in rows if row[ "price" ] ) , None )
	return qty , round( priced[ "price" ] * math.ceil( qty / priced[ "pack_size" ] - 1e-9 ) , 2 ) if priced else None


def view( item: Item , today: date ) -> dict[ str , Any ]:
	"""Everything worked out about an item, for a reply."""
	good , bad = usable( item , today ) , expired( item , today )
	rate , source = use_rate( item , today )
	reasons = reorder_reasons( item , today )
	ordered = item.get( "order" ) is not None
	dates = [ found for lot in item[ "lots" ] if ( found := lot_date( lot ) ) is not None and found >= today ]
	next_expiry = min( dates ) if dates else None
	days_left = ( next_expiry - today ).days if next_expiry is not None else None
	missing = not item[ "never_expires" ] and any( not lot.get( "expires_on" ) for lot in item[ "lots" ] )
	out = runs_out_on( item , rate , today )

	status = STATUS_OK
	if bad > 0:
		status = STATUS_EXPIRED
	elif reasons and not ordered:
		status = STATUS_OUT if good <= 0 else STATUS_EXPIRING if reasons == [ REASON_EXPIRING ] else STATUS_LOW
	elif days_left is not None and days_left <= SOON_DAYS:
		status = STATUS_EXPIRING
	elif ordered:
		status = STATUS_ON_ORDER
	elif missing:
		status = STATUS_DATE_MISSING
	elif days_left is not None and days_left <= HORIZON_DAYS:
		status = STATUS_EXPIRING_LATER

	return {
		"usable_qty": good ,
		"expired_qty": bad ,
		"next_expiry": next_expiry.isoformat() if next_expiry else None ,
		"days_to_expiry": days_left ,
		"date_missing": missing ,
		"rate_per_day": round( rate , 4 ) if rate else None ,
		"rate_source": source ,
		"runs_out_on": out.isoformat() if out else None ,
		"reorder_level": reorder_level( item ) ,
		"reorder": bool( reasons ) and not ordered ,
		"reorder_reasons": reasons ,
		"needed_qty": needed( item , today ) if reasons else 0.0 ,
		"suggested_qty": suggested( item , today ) if reasons else 0.0 ,
		"status": status ,
	}


def summary( items: list[ Item ] , today: date ) -> dict[ str , Any ]:
	"""A kit at a glance: how many of its items are in each state. One item
	can count in several."""
	views = [ view( item , today ) for item in items ]
	dates = [ one[ "next_expiry" ] for one in views if one[ "next_expiry" ] ]
	return {
		"items": len( items ) ,
		"expired": sum( one[ "expired_qty" ] > 0 for one in views ) ,
		"expiring": sum( one[ "days_to_expiry" ] is not None and one[ "days_to_expiry" ] <= SOON_DAYS for one in views ) ,
		"to_buy": sum( one[ "reorder" ] for one in views ) ,
		"on_order": sum( item.get( "order" ) is not None for item in items ) ,
		"date_missing": sum( one[ "date_missing" ] for one in views ) ,
		"ok": sum( one[ "status" ] in ( STATUS_OK , STATUS_EXPIRING_LATER ) for one in views ) ,
		"next_expiry": min( dates ) if dates else None ,
	}
