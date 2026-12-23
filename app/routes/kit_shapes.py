"""What the kit routes share: how a kit and an item look in a request and a
reply, who may open which, and how a rule saying no becomes a status."""
from __future__ import annotations

from collections.abc import Iterator
from contextlib import contextmanager
from datetime import date
from typing import Annotated , Any , ClassVar , Literal

import msgspec
from msgspec import UNSET , Meta , UnsetType
from starlette.requests import Request

from app.apidocs import PATH , Reply
from app.apidocs import Request as RequestType
from app.core.db import Record , Store
from app.core.security import actor_from , scope_from
from app.kits import stock
from app.models import RestoreError , kit_shares , kits , users , utc_now
from app.routes.helpers import DateTime , Refused , get_store , restore_refusal

KitID = Annotated[ str , PATH , Meta( description="The kit's id." ) ]
ItemID = Annotated[ str , PATH , Meta( description="The item's id, in that kit." ) ]
Day = Annotated[ str , Meta( pattern=r"^\d{4}-\d{2}-\d{2}$" , description="A day, as 2027-05-31." , extra={ "error": "bad_date" } ) ]
Quantity = Annotated[ float , Meta( gt=0 , le=100000 , extra={ "error": "bad_quantity" } ) ]
Level = Annotated[ float , Meta( ge=0 , le=100000 , extra={ "error": "bad_quantity" } ) ]
ItemName = Annotated[ str , Meta( min_length=1 , max_length=160 , extra={ "error": "bad_item_name" } ) ]
KitName = Annotated[ str , Meta( min_length=1 , max_length=kits.NAME_MAX , extra={ "error": "bad_kit_name" } ) ]
# The store's own id for a picture, not an address: 71K8Q+pPgWL at Amazon, a
# longer one ending in the kind of file at Walmart, GUEST_ and an id at Target,
# costco_ and an id for Costco (app/kits/stores.py).
IMAGE_PATTERN = r"^([A-Za-z0-9][A-Za-z0-9+-]{7,19}|[0-9a-f-]{36}\.[0-9a-f]{32}\.(jpeg|jpg|png|webp)|(GUEST|costco)_[0-9a-f-]{36})?$"
Access = Literal[ "owner" , "edit" , "view" ]
Status = Literal[ "expired" , "out" , "low" , "expiring" , "on_order" , "date_missing" , "expiring_later" , "ok" ]


class LotInput( RequestType ):
	qty: Quantity
	expires_on: Annotated[ Day | None , Meta( description="The date printed on it, good through that day. null when it has none, or it is not known yet." ) ] = None


class Rate( msgspec.Struct , kw_only=True , forbid_unknown_fields=True ):
	api_name: ClassVar[ str ] = "UseRate"

	qty: Quantity
	days: Annotated[ int , Meta( ge=1 , le=3650 , description="How many days that much lasts." ) ]


class ItemFields( RequestType ):
	"""Everything about an item that is typed in, but its name and stock."""

	category: Annotated[ str , Meta( max_length=60 ) ] | UnsetType = UNSET
	unit: Annotated[ str , Meta( max_length=30 , description="What one is: box, pair, bottle." ) ] | UnsetType = UNSET
	notes: Annotated[ str , Meta( max_length=1000 ) ] | UnsetType = UNSET
	target_qty: Annotated[ Level , Meta( description="How many the kit should hold. 0 with no reorder_at: only kept track of, never on the reorder list." ) ] | UnsetType = UNSET
	reorder_at: Annotated[ Level | None , Meta( description="Buy more at this many or fewer. null: half of target_qty, rounded down." ) ] | UnsetType = UNSET
	pack_size: Annotated[ Quantity , Meta( description="How many come in one pack; what to buy is rounded up to whole packs." ) ] | UnsetType = UNSET
	lead_days: Annotated[ int , Meta( ge=0 , le=365 , description="Days from ordering to having it." ) ] | UnsetType = UNSET
	never_expires: Annotated[ bool , Meta( description="It has no date and needs none, such as scissors." ) ] | UnsetType = UNSET
	manual_rate: Annotated[ Rate | None , Meta( description="How fast it is used. null: learned from what was used." ) ] | UnsetType = UNSET
	url: Annotated[ str , Meta( max_length=2000 , pattern=r"^(https?://\S+)?$" , description="Where to buy it again." , extra={ "error": "bad_url" } ) ] | UnsetType = UNSET
	asin: Annotated[ str , Meta( max_length=20 , pattern=r"^[A-Za-z0-9]*$" , description="Its Amazon product number." ) ] | UnsetType = UNSET
	image: Annotated[ str , Meta( pattern=IMAGE_PATTERN , description="The store's id for its picture, as in the picture's address: 71K8Q+pPgWL at Amazon, <36 characters>.<32 characters>.jpeg at Walmart, GUEST_<36 characters> at Target, costco_<36 characters> for Costco. Empty: looked up by asin." ) ] | UnsetType = UNSET
	price: Annotated[ Annotated[ float , Meta( ge=0 , le=1000000 ) ] | None , Meta( description="What one pack cost." ) ] | UnsetType = UNSET
	shelf_months: Annotated[ Annotated[ int , Meta( ge=1 , le=600 ) ] | None , Meta( description="How long one usually keeps, in months. Only a hint beside the date field." ) ] | UnsetType = UNSET


class NewItem( ItemFields , kw_only=True ):
	name: ItemName
	lots: Annotated[ list[ LotInput ] , Meta( max_length=kits.LOTS_MAX , description="What is there now. Two boxes with different dates are two lots." ) ] = []


class Lot( Reply ):
	qty: float
	expires_on: str | None


class Order( Reply ):
	qty: float
	ordered_on: str


class Item( Reply , kw_only=True ):
	api_name: ClassVar[ str ] = "KitItem"

	id: str
	rev: Annotated[ int , Meta( description="Goes up with every edit; send it back as expect_rev." ) ]
	name: str
	category: str
	unit: str
	notes: str
	target_qty: float
	reorder_at: float | None
	pack_size: float
	lead_days: int
	never_expires: bool
	manual_rate: Rate | None
	url: str
	asin: str
	image: Annotated[ str , Meta( description="The store's id for its picture, for GET /api/item-picture." ) ] = ""
	price: float | None
	shelf_months: int | None
	lots: Annotated[ list[ Lot ] , Meta( description="Soonest expiration first; no date last." ) ]
	order: Annotated[ Order | None , Meta( description="Set while an order is on its way." ) ]
	usable_qty: Annotated[ float , Meta( description="What has not expired." ) ]
	expired_qty: float
	next_expiry: str | None
	days_to_expiry: int | None
	date_missing: Annotated[ bool , Meta( description="Something in stock has no date, and the item is not marked never_expires." ) ]
	rate_per_day: float | None
	rate_source: Annotated[ Literal[ "manual" , "learned" , "none" ] , Meta( description="none: not enough history yet (2 uses, 14 days apart from today)." ) ]
	runs_out_on: Annotated[ str | None , Meta( description="When the good stock is gone at this rate, not counting what expires first." ) ]
	reorder_level: float
	reorder: Annotated[ bool , Meta( description="Time to buy, and not on order yet." ) ]
	reorder_reasons: list[ Literal[ "low" , "runs_out" , "expiring" ] ]
	needed_qty: Annotated[ float , Meta( description="How many it is short of its target, before rounding up to whole packs. 0 when there is no need to buy." ) ]
	suggested_qty: Annotated[ float , Meta( description="How many to buy, in whole packs. 0 when there is no need." ) ]
	status: Annotated[ Status , Meta( description="The one thing about it that matters most." ) ]


class Summary( Reply ):
	"""One item can count in several of these."""

	api_name: ClassVar[ str ] = "KitSummary"

	items: int
	expired: int
	expiring: Annotated[ int , Meta( description="Expiring within 30 days." ) ]
	to_buy: int
	on_order: int
	date_missing: int
	ok: int
	next_expiry: str | None


class KitCard( Reply ):
	api_name: ClassVar[ str ] = "KitCard"

	id: str
	rev: int
	name: str
	situation: str
	location: str
	notes: str
	access: Annotated[ Access , Meta( description="What you may do with it." ) ]
	owner_name: Annotated[ str , Meta( description="Whose it is; empty for your own." ) ]
	last_checked_on: str | None
	summary: Summary
	updated_at: DateTime


class Share( Reply ):
	user_id: int
	display_name: str
	access: Literal[ "edit" , "view" ]


class Kit( KitCard , kw_only=True ):
	api_name: ClassVar[ str ] = "Kit"

	items: list[ Item ]
	shares: Annotated[ list[ Share ] , Meta( description="Who else has it. Empty unless it is yours." ) ]


class ItemReply( Reply , kw_only=True ):
	item: Item


class StockReply( Reply ):
	item: Item
	change_id: Annotated[ str , Meta( description="Takes this change back, while it is the item's latest (the undo route)." ) ]


def today( request: Request ) -> date:
	"""The day it is for whoever asked. Something good through today must not
	turn expired in the afternoon because it is already tomorrow in UTC, so a
	page says its own date (api.js). Taken only within a day of UTC's, which
	every time zone is; an API key that says nothing gets UTC's."""
	here = utc_now().date()
	try:
		said = date.fromisoformat( request.headers.get( "x-local-date" , "" ) )
	except ValueError:
		return here
	return said if abs( ( said - here ).days ) <= 1 else here


def me( request: Request ) -> users.User:
	actor = actor_from( request )
	assert actor is not None  # the guard let them in
	return actor.user


def check_day( value: str | None ) -> str | None:
	"""A day that exists: the pattern lets 2027-02-31 through."""
	if value is not None:
		try:
			if not 1990 <= date.fromisoformat( value ).year <= 2200:
				raise ValueError
		except ValueError:
			raise Refused( 400 , "bad_date" ) from None
	return value


def lots_from( lots: list[ LotInput ] ) -> list[ dict[ str , Any ] ]:
	return [ { "qty": lot.qty , "expires_on": check_day( lot.expires_on ) } for lot in lots ]


def fields_from( body: ItemFields ) -> dict[ str , Any ]:
	"""The item fields a request sent, ready to store."""
	fields = { name: value for name in kits.ITEM_FIELDS if ( value := getattr( body , name , UNSET ) ) is not UNSET }
	if fields.get( "manual_rate" ) is not None:
		fields[ "manual_rate" ] = msgspec.to_builtins( fields[ "manual_rate" ] )
	for name in ( "name" , "category" , "unit" , "notes" , "url" ):
		if name in fields:
			fields[ name ] = fields[ name ].strip()
	if fields.get( "name" ) == "":
		raise Refused( 400 , "bad_item_name" )
	return fields


@contextmanager
def refusals() -> Iterator[ None ]:
	"""Every kit rule saying no, as the status that says it."""
	try:
		yield
	except ( kits.KitMissingError , kits.ItemMissingError ) as refusal:
		raise Refused( 404 , str( refusal ) ) from None
	except kit_shares.KitAccessError as refusal:
		raise Refused( 403 , str( refusal ) ) from None
	except kit_shares.ShareError as refusal:
		raise Refused( 400 , str( refusal ) ) from None
	except kits.KitError as refusal:
		raise Refused( 409 , str( refusal ) ) from None
	except RestoreError as refusal:
		raise restore_refusal( refusal ) from None


def allow( request: Request , kit_id: str , need: str ) -> tuple[ Record , str ]:
	"""The kit, if whoever asked may do this to it. Inside refusals()."""
	return kit_shares.kit_for( get_store( request ) , me( request ).id , kit_id , need )


def changed( request: Request ) -> None:
	"""Open pages showing kits read them again."""
	request.app.state.changes.tell( scope_from( request ) or "" , "kits" )


def item_view( item: Record , day: date ) -> Item:
	return msgspec.convert( { **item , **stock.view( item , day ) } , Item )


def names_in( store: Store ) -> dict[ int , str ]:
	return { user.id: user.display_name for user in users.list_users( store ) }


def card_fields( kit: Record , access: str , names: dict[ int , str ] , day: date ) -> dict[ str , Any ]:
	return {
		**{ name: kit[ name ] for name in ( "id" , "rev" , "name" , "situation" , "location" , "notes" , "last_checked_on" , "updated_at" ) } ,
		"access": access ,
		"owner_name": "" if access == kit_shares.OWN else names.get( kit[ "user_id" ] , "" ) ,
		"summary": stock.summary( kits.live_items( kit ) , day ) ,
	}


def kit_view( request: Request , kit: Record , access: str ) -> Kit:
	store = get_store( request )
	names , day = names_in( store ) , today( request )
	shares = kit_shares.shares_of( store , kit[ "id" ] ) if access == kit_shares.OWN else []
	return Kit(
		**msgspec.structs.asdict( msgspec.convert( card_fields( kit , access , names , day ) , KitCard ) ) ,
		items=[ item_view( item , day ) for item in kits.live_items( kit ) ] ,
		shares=sorted(
			( Share( user_id=share[ "user_id" ] , display_name=names[ share[ "user_id" ] ] , access=share[ "access" ] ) for share in shares if share[ "user_id" ] in names ) ,
			key=lambda share: share.display_name.lower() ,
		) ,
	)
