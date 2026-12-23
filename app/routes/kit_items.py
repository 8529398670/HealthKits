"""What is in a kit: adding and changing items, and what happens to their
stock. Every stock change answers with a change_id, which the undo route takes
back while it is still the item's latest."""
from __future__ import annotations

from typing import Annotated , Any , Literal

from msgspec import UNSET , Meta , UnsetType
from starlette.requests import Request

from app.apidocs import Reply , route
from app.apidocs import Request as RequestType
from app.core.db import Record
from app.models import kit_shares , kits
from app.routes.admin import OkReply
from app.routes.helpers import DateTime , get_store
from app.routes.kit_shapes import (
	Day , ItemFields , ItemID , ItemName , ItemReply , KitID , LotInput , NewItem , Quantity , StockReply ,
	allow , changed , check_day , fields_from , item_view , lots_from , me , refusals , today ,
)

TAG = "Kit items"
Lots = Annotated[ list[ LotInput ] , Meta( max_length=kits.LOTS_MAX ) ]


class ItemPath( RequestType ):
	kit_id: KitID
	item_id: ItemID


def _item_reply( request: Request , kit: Record , item_id: str ) -> ItemReply:
	changed( request )
	return ItemReply( item=item_view( kits.find_item( kit , item_id ) , today( request ) ) )


def _stock_reply( request: Request , kit: Record , item_id: str ) -> StockReply:
	changed( request )
	item = kits.find_item( kit , item_id )
	return StockReply( item=item_view( item , today( request ) ) , change_id=item[ "history" ][ -1 ][ "id" ] )


class AddItem( NewItem , kw_only=True ):
	kit_id: KitID


@route(
	"POST /api/kits/{kit_id}/items" , summary="Add an item" , tag=TAG , status=201 , errors=( 400 , 403 , 404 , 409 ) ,
	description="Add an item to a kit, with what is there now. Leave expires_on null rather than guess a date: "
	"the item is then listed as missing one. For many at once, use the import." ,
	mcp="kit_items_add" ,
)
def add_item( request: Request , body: AddItem ) -> ItemReply:
	with refusals():
		allow( request , body.kit_id , kit_shares.EDIT )
		item = kits.new_item( fields_from( body ) , lots_from( body.lots ) )
		kit = kits.add_items( get_store( request ) , body.kit_id , [ item ] )
	return _item_reply( request , kit , item[ "id" ] )


class HistoryEntry( Reply ):
	id: str
	at: DateTime
	kind: Annotated[ Literal[ "used" , "restocked" , "discarded" , "corrected" ] , Meta( description="corrected: counted again, and qty is the new total." ) ]
	qty: float
	by_name: str


class ItemDetail( ItemReply , kw_only=True ):
	history: Annotated[ list[ HistoryEntry ] , Meta( description="Newest first, up to 60." ) ]


@route(
	"GET /api/kits/{kit_id}/items/{item_id}" , summary="Read an item" , tag=TAG , errors=( 404 , ) ,
	description="One item, with what happened to its stock." ,
	mcp="kit_items_get" , read_only=True ,
)
def get_item( request: Request , body: ItemPath ) -> ItemDetail:
	with refusals():
		kit , _ = allow( request , body.kit_id , kit_shares.VIEW )
		item = kits.find_item( kit , body.item_id )
	return ItemDetail(
		item=item_view( item , today( request ) ) ,
		history=[ HistoryEntry( **{ name: entry[ name ] for name in ( "id" , "at" , "kind" , "qty" , "by_name" ) } ) for entry in reversed( item[ "history" ] ) ] ,
	)


class EditItem( ItemFields , kw_only=True ):
	kit_id: KitID
	item_id: ItemID
	name: ItemName | UnsetType = UNSET
	expect_rev: Annotated[ int | None , Meta( description="The rev you last saw. An item edited since is refused with 409." ) ] = None


@route(
	"POST /api/kits/{kit_id}/items/{item_id}" , summary="Change an item" , tag=TAG , errors=( 400 , 403 , 404 , 409 ) ,
	description="Change what an item is, when to reorder it or where to buy it. What is left out stays. "
	"Its stock and dates change through use, restock, discard and count." ,
	bulk=True ,
	mcp="kit_items_edit" ,
)
def edit_item( request: Request , body: EditItem ) -> ItemReply:
	with refusals():
		allow( request , body.kit_id , kit_shares.EDIT )
		kit = kits.edit_item( get_store( request ) , body.kit_id , body.item_id , fields_from( body ) , body.expect_rev )
	return _item_reply( request , kit , body.item_id )


@route(
	"POST /api/kits/{kit_id}/items/{item_id}/delete" , summary="Remove an item" , tag=TAG , errors=( 403 , 404 ) ,
	description="Take an item off the kit's list, with its history. It can be restored for 10 minutes. "
	"To throw out expired stock and keep the item, use discard." ,
	bulk=True ,
	mcp="kit_items_delete" , destructive=True ,
)
def delete_item( request: Request , body: ItemPath ) -> OkReply:
	with refusals():
		allow( request , body.kit_id , kit_shares.EDIT )
		kits.delete_item( get_store( request ) , body.kit_id , body.item_id , me( request ).id )
	changed( request )
	return OkReply( ok=True )


@route(
	"POST /api/kits/{kit_id}/items/{item_id}/restore" , summary="Restore a removed item" , tag=TAG , errors=( 403 , 404 , 409 ) ,
	description="Put back an item removed in the last 10 minutes." ,
	bulk=True ,
	mcp="kit_items_restore" ,
)
def restore_item( request: Request , body: ItemPath ) -> ItemReply:
	with refusals():
		allow( request , body.kit_id , kit_shares.EDIT )
		kit = kits.restore_item( get_store( request ) , body.kit_id , body.item_id )
	return _item_reply( request , kit , body.item_id )


class MoveItem( ItemPath , kw_only=True ):
	to_kit_id: Annotated[ str , Meta( description="The kit to put it in. You need edit access to both." ) ]


@route(
	"POST /api/kits/{kit_id}/items/{item_id}/move" , summary="Move an item to another kit" , tag=TAG , errors=( 403 , 404 , 409 ) ,
	description="Put an item in another kit, with its stock, dates and history. It keeps its id. "
	"This is how an item sorted into the wrong kit is put right; moving it back undoes it." ,
	bulk=True ,
	mcp="kit_items_move" ,
)
def move_item( request: Request , body: MoveItem ) -> ItemReply:
	with refusals():
		allow( request , body.kit_id , kit_shares.EDIT )
		allow( request , body.to_kit_id , kit_shares.EDIT )
		kit = kits.move_item( get_store( request ) , body.kit_id , body.item_id , body.to_kit_id )
	return _item_reply( request , kit , body.item_id )


class CopyItem( ItemPath , kw_only=True ):
	to_kit_id: Annotated[ str , Meta( description="The kit to put the copy in. You need edit access to it." ) ]
	with_stock: Annotated[ bool , Meta( description="Copy the quantities and dates too. false: the copy starts with none in stock." ) ] = False


@route(
	"POST /api/kits/{kit_id}/items/{item_id}/copy" , summary="Copy an item to another kit" , tag=TAG , status=201 , errors=( 403 , 404 , 409 ) ,
	description="Put a copy of an item in another kit and leave the original where it is. The copy has its own id and an empty history. "
	"To take the item out of this kit, use move." ,
	mcp="kit_items_copy" ,
)
def copy_item( request: Request , body: CopyItem ) -> ItemReply:
	with refusals():
		allow( request , body.kit_id , kit_shares.VIEW )
		allow( request , body.to_kit_id , kit_shares.EDIT )
		kit , made = kits.copy_item( get_store( request ) , body.kit_id , body.item_id , body.to_kit_id , body.with_stock )
	return _item_reply( request , kit , made )


class UseItem( ItemPath , kw_only=True ):
	qty: Quantity = 1.0


@route(
	"POST /api/kits/{kit_id}/items/{item_id}/use" , summary="Use an item" , tag=TAG , errors=( 403 , 404 , 409 ) ,
	description="Take some out because it was used. It comes from the lot that expires soonest, and the use rate is learned from this." ,
	bulk=True ,
	mcp="kit_items_use" ,
)
def use_item( request: Request , body: UseItem ) -> StockReply:
	with refusals():
		allow( request , body.kit_id , kit_shares.EDIT )
		kit = kits.use_item( get_store( request ) , body.kit_id , body.item_id , body.qty , me( request ).display_name , today( request ) )
	return _stock_reply( request , kit , body.item_id )


class RestockItem( ItemPath , kw_only=True ):
	lots: Annotated[ Lots , Meta( min_length=1 , description="What came in, each with the date printed on it." ) ]
	received: Annotated[ bool , Meta( description="It is the order that was on its way, which this closes." ) ] = False


@route(
	"POST /api/kits/{kit_id}/items/{item_id}/restock" , summary="Restock an item" , tag=TAG , errors=( 400 , 403 , 404 , 409 ) ,
	description="Add stock, with its expiration dates. Read the date off the package; never work one out." ,
	bulk=True ,
	mcp="kit_items_restock" ,
)
def restock_item( request: Request , body: RestockItem ) -> StockReply:
	with refusals():
		allow( request , body.kit_id , kit_shares.EDIT )
		kit = kits.restock_item( get_store( request ) , body.kit_id , body.item_id , lots_from( body.lots ) , me( request ).display_name , body.received )
	return _stock_reply( request , kit , body.item_id )


class DiscardItem( ItemPath , kw_only=True ):
	expires_on: Annotated[ Annotated[ str , Meta( pattern=r"^(\d{4}-\d{2}-\d{2})?$" ) ] | None , Meta( description="Which lot, by its date; empty for the one without a date. null: everything expired." ) ] = None
	qty: Annotated[ Quantity | None , Meta( description="How many of that lot. null: all of it." ) ] = None


@route(
	"POST /api/kits/{kit_id}/items/{item_id}/discard" , summary="Throw stock out" , tag=TAG , errors=( 403 , 404 , 409 ) ,
	description="Take out what expired, or one lot. It does not count as use, so the use rate stays right." ,
	bulk=True ,
	mcp="kit_items_discard" , destructive=True ,
)
def discard_item( request: Request , body: DiscardItem ) -> StockReply:
	with refusals():
		allow( request , body.kit_id , kit_shares.EDIT )
		kit = kits.discard_item( get_store( request ) , body.kit_id , body.item_id , body.expires_on , body.qty , me( request ).display_name , today( request ) )
	return _stock_reply( request , kit , body.item_id )


class CountItem( ItemPath , kw_only=True ):
	lots: Annotated[ Lots , Meta( description="Everything that is there, replacing what was listed. Empty: none." ) ]


@route(
	"POST /api/kits/{kit_id}/items/{item_id}/count" , summary="Correct an item's stock" , tag=TAG , errors=( 400 , 403 , 404 , 409 ) ,
	description="Say what is really there: quantities and dates replace the listed ones. Also how a missing date is filled in. It does not count as use." ,
	bulk=True ,
	mcp="kit_items_count" ,
)
def count_item( request: Request , body: CountItem ) -> StockReply:
	with refusals():
		allow( request , body.kit_id , kit_shares.EDIT )
		kit = kits.count_item( get_store( request ) , body.kit_id , body.item_id , lots_from( body.lots ) , me( request ).display_name )
	return _stock_reply( request , kit , body.item_id )


class UndoStock( ItemPath , kw_only=True ):
	change_id: Annotated[ str , Meta( description="The change_id a stock change answered with." ) ]


@route(
	"POST /api/kits/{kit_id}/items/{item_id}/undo" , summary="Undo a stock change" , tag=TAG , errors=( 403 , 404 , 409 ) ,
	description="Take back the item's latest use, restock, discard or count. Refused once something else happened to it." ,
	mcp="kit_items_undo" ,
)
def undo_stock( request: Request , body: UndoStock ) -> ItemReply:
	with refusals():
		allow( request , body.kit_id , kit_shares.EDIT )
		kit = kits.undo_stock( get_store( request ) , body.kit_id , body.item_id , body.change_id )
	return _item_reply( request , kit , body.item_id )


class OrderItem( ItemPath , kw_only=True ):
	qty: Annotated[ Quantity | None , Meta( description="How many were ordered. null: it is not on order after all." ) ]
	ordered_on: Annotated[ Day | None , Meta( description="null: today." ) ] = None


@route(
	"POST /api/kits/{kit_id}/items/{item_id}/order" , summary="Mark an item ordered" , tag=TAG , errors=( 400 , 403 , 404 ) ,
	description="Note that more is on its way, so it leaves the reorder list. This buys nothing. When it arrives, restock with received true." ,
	bulk=True ,
	mcp="kit_items_mark_ordered" ,
)
def order_item( request: Request , body: OrderItem ) -> ItemReply:
	order: dict[ str , Any ] | None = None
	if body.qty is not None:
		order = { "qty": body.qty , "ordered_on": check_day( body.ordered_on ) or today( request ).isoformat() }
	with refusals():
		allow( request , body.kit_id , kit_shares.EDIT )
		kit = kits.set_order( get_store( request ) , body.kit_id , body.item_id , order )
	return _item_reply( request , kit , body.item_id )
