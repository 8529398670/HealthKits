"""Across every kit someone may open: the counts, the items that need
something done, and one kit written out to keep or move."""
from __future__ import annotations

from typing import Annotated , Any , Literal

import msgspec
from msgspec import Meta
from starlette.requests import Request

from app.apidocs import QUERY , Reply , route
from app.apidocs import Request as RequestType
from app.kits import stock
from app.models import kit_shares , kits
from app.routes.helpers import Dir , Page , Paged , get_store , match_rows , sorted_page
from app.routes.kit_shapes import Access , Item , KitID , Lot , Rate , Summary , allow , me , refusals , today

TAG = "Kits"
ATTENTION = ( stock.STATUS_EXPIRED , stock.STATUS_OUT , stock.STATUS_LOW , stock.STATUS_EXPIRING , stock.STATUS_DATE_MISSING )


class Overview( Reply ):
	kits: int
	summary: Summary


@route(
	"GET /api/overview" , summary="Count what needs doing" , tag=TAG ,
	description="All your kits and those shared with you at once: how many items have expired, are expiring, need buying or miss a date." ,
	mcp="kits_overview" , read_only=True ,
)
def overview( request: Request ) -> Overview:
	found = kit_shares.kits_for( get_store( request ) , me( request ).id )
	items = [ item for kit , _ in found for item in kits.live_items( kit ) ]
	return Overview( kits=len( found ) , summary=msgspec.convert( stock.summary( items , today( request ) ) , Summary ) )


class KitItemRow( Item , kw_only=True ):
	api_name = "KitItemRow"

	kit_id: str
	kit_name: str
	access: Access


class ListItems( Page ):
	show: Annotated[
		Literal[ "attention" , "reorder" , "on_order" , "expired" , "expiring" , "date_missing" , "all" ] ,
		QUERY ,
		Meta( description="attention: anything expired, out, low, expiring within 30 days or missing a date. reorder: what to buy. expiring: within 90 days. Default all." ) ,
	] = "all"
	kit_id: Annotated[ str , QUERY , Meta( description="Only this kit." ) ] = ""
	q: Annotated[ str , QUERY , Meta( max_length=100 , description="Words in the item's, its category's or its kit's name." ) ] = ""
	sort: Annotated[
		Literal[ "" , "name" , "kit_name" , "usable_qty" , "next_expiry" , "runs_out_on" , "suggested_qty" ] ,
		QUERY ,
		Meta( description="Default: what matters most first, or by name within one kit." ) ,
	] = ""
	dir: Dir = ""


class ItemsReply( Paged ):
	items: list[ KitItemRow ]


ORDER = ( *ATTENTION[ :4 ] , stock.STATUS_ON_ORDER , stock.STATUS_DATE_MISSING , stock.STATUS_EXPIRING_LATER , stock.STATUS_OK )


def _shown( row: dict[ str , Any ] , show: str ) -> bool:
	match show:
		case "attention":
			return row[ "status" ] in ATTENTION
		case "reorder":
			return row[ "reorder" ]
		case "on_order":
			return row[ "order" ] is not None
		case "expired":
			return row[ "expired_qty" ] > 0
		case "expiring":
			return row[ "days_to_expiry" ] is not None and row[ "days_to_expiry" ] <= stock.HORIZON_DAYS
		case "date_missing":
			return row[ "date_missing" ]
	return True


@route(
	"GET /api/kit-items" , summary="Find items across kits" , tag=TAG ,
	description="The items in every kit you may open, or the ones that need something: what to buy, what expired, what is about to." ,
	mcp="kit_items_list" , read_only=True ,
)
def list_items( request: Request , body: ListItems ) -> ItemsReply:
	day = today( request )
	rows = [
		{ **item , **stock.view( item , day ) , "kit_id": kit[ "id" ] , "kit_name": kit[ "name" ] , "access": access }
		for kit , access in kit_shares.kits_for( get_store( request ) , me( request ).id )
		if body.kit_id in ( "" , kit[ "id" ] )
		for item in kits.live_items( kit )
	]
	rows = [ row for row in rows if _shown( row , body.show ) ]
	if body.kit_id:
		# By name, so an item stays where it is as its stock changes.
		rows.sort( key=lambda row: row[ "name" ].lower() )
	else:
		rows.sort( key=lambda row: ( ORDER.index( row[ "status" ] ) , row[ "next_expiry" ] or "9999" , row[ "name" ].lower() ) )
	page = sorted_page( match_rows( rows , body.q , "name" , "category" , "kit_name" ) , body.sort , body.dir , body )
	return ItemsReply( items=msgspec.convert( page.pop( "rows" ) , list[ KitItemRow ] ) , **page )


class ExportKit( RequestType ):
	kit_id: KitID


class ExportedItem( Reply , kw_only=True ):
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
	image: str = ""
	price: float | None
	shelf_months: int | None
	lots: list[ Lot ]


class ExportReply( Reply ):
	health_kit: Annotated[ int , Meta( description="The format's version." ) ]
	name: str
	situation: str
	location: str
	notes: str
	items: list[ ExportedItem ]


@route(
	"GET /api/kits/{kit_id}/export" , summary="Export a kit" , tag=TAG , errors=( 404 , ) ,
	description="A kit's items and stock without ids or history. The Import screen reads it back, and each item is what the import route takes." ,
	mcp="kits_export" , read_only=True ,
)
def export_kit( request: Request , body: ExportKit ) -> ExportReply:
	with refusals():
		kit , _ = allow( request , body.kit_id , kit_shares.VIEW )
	return msgspec.convert( { "health_kit": 1 , **kit , "items": kits.live_items( kit ) } , ExportReply )
