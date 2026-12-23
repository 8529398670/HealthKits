"""Kits: a named list of supplies, and everything in it. The items live inside
the kit's one record, so every change to a kit is one atomic update_value, and
copying or moving an account carries its kits whole.

A stock change (use, restock, discard, correct, receive) adds a line to the
item's history, holding the lots as they were. undo_stock puts the newest one
back, and refuses any other: the stock has moved on since.
"""
from __future__ import annotations

import copy
from collections.abc import Callable
from datetime import date
from typing import Any

from app.core import encryption
from app.core.db import BUCKET_KIT_SHARES , BUCKET_KITS , Record , Store , Transaction
from app.kits import stock
from app.models import RestoreGoneError , deleted_long_ago , mark_deleted , to_iso , unmark_deleted , utc_now
from app.models.user_data import register_user_data_records

NAME_MAX = 80
ITEMS_MAX = 300
KITS_MAX = 200
LOTS_MAX = 40
HISTORY_MAX = 60
# How many of the newest history lines still hold what they replaced.
UNDO_MAX = 20

KIT_FIELDS = ( "name" , "situation" , "location" , "notes" )
ITEM_FIELDS = (
	"name" , "category" , "unit" , "notes" , "target_qty" , "reorder_at" , "pack_size" , "lead_days" ,
	"never_expires" , "manual_rate" , "url" , "asin" , "image" , "price" , "shelf_months" ,
)


class KitError( Exception ):
	"""A rule saying no. The message is an error code language.yaml words."""


class KitMissingError( KitError ):
	def __init__( self ) -> None:
		super().__init__( "no_such_kit" )


class ItemMissingError( KitError ):
	def __init__( self ) -> None:
		super().__init__( "no_such_item" )


class KitLimitError( KitError ):
	"""Too many kits, items or lots."""


class StaleError( KitError ):
	"""Somebody changed it first."""

	def __init__( self ) -> None:
		super().__init__( "changed_meanwhile" )


class StockError( KitError ):
	"""More than there is, or nothing to do."""


def new_item( fields: dict[ str , Any ] , lots: list[ dict[ str , Any ] ] | None = None , batch_id: str = "" ) -> Record:
	"""An item's record, with every field present."""
	item: Record = {
		"id": encryption.url_token( 12 ) ,
		"name": "" ,
		"category": "" ,
		"unit": "" ,
		"notes": "" ,
		"target_qty": 1.0 ,
		"reorder_at": None ,
		"pack_size": 1.0 ,
		"lead_days": 7 ,
		"never_expires": False ,
		"manual_rate": None ,
		"url": "" ,
		"asin": "" ,
		"image": "" ,
		"price": None ,
		"shelf_months": None ,
		"lots": make_lots( lots or [] ) ,
		"history": [] ,
		"order": None ,
		"batch_id": batch_id ,
		"rev": 1 ,
		"created_at": to_iso( utc_now() ) ,
		"deleted_at": None ,
		"deleted_by": None ,
	}
	item.update( { name: fields[ name ] for name in ITEM_FIELDS if name in fields } )
	return item


def make_lots( lots: list[ dict[ str , Any ] ] ) -> list[ dict[ str , Any ] ]:
	"""Lots as stored: soonest first, and two with the same date as one."""
	merged: dict[ str | None , float ] = {}
	for lot in lots:
		if lot[ "qty" ] > 0:
			when = lot.get( "expires_on" ) or None
			merged[ when ] = stock.tidy( merged.get( when , 0 ) + lot[ "qty" ] )
	if len( merged ) > LOTS_MAX:
		raise KitLimitError( "too_many_lots" )
	return stock.in_order( [ { "qty": qty , "expires_on": when } for when , qty in merged.items() ] )


def live_items( kit: Record ) -> list[ Record ]:
	return [ item for item in kit[ "items" ] if item.get( "deleted_at" ) is None ]


def find_item( kit: Record , item_id: str ) -> Record:
	for item in live_items( kit ):
		if item[ "id" ] == item_id:
			return item
	raise ItemMissingError()


# ---------------------------------------------------------------------------
# kits
# ---------------------------------------------------------------------------


def list_kits( store: Store ) -> list[ Record ]:
	"""Every kit in the database that is not deleted; the caller keeps the
	ones the person may open (app/models/kit_shares.py)."""
	return [ kit for _ , kit in store.all( BUCKET_KITS ) if kit.get( "deleted_at" ) is None ]


def get_kit( store: Store , kit_id: str ) -> Record | None:
	kit = store.get( BUCKET_KITS , kit_id )
	return None if kit is None or kit.get( "deleted_at" ) is not None else kit


def _room_for_kit( tx: Transaction , user_id: int ) -> None:
	owned = sum( kit[ "user_id" ] == user_id and kit.get( "deleted_at" ) is None for _ , kit in tx.all( BUCKET_KITS ) )
	if owned >= KITS_MAX:
		raise KitLimitError( "too_many_kits" )


def create_kit( store: Store , user_id: int , fields: dict[ str , Any ] , items: list[ Record ] ) -> Record:
	now = to_iso( utc_now() )
	kit: Record = {
		"id": encryption.url_token( 12 ) ,
		"user_id": user_id ,
		"name": "" ,
		"situation": "" ,
		"location": "" ,
		"notes": "" ,
		**{ name: fields[ name ] for name in KIT_FIELDS if name in fields } ,
		"last_checked_on": None ,
		"items": items ,
		"rev": 1 ,
		"created_at": now ,
		"updated_at": now ,
		"deleted_at": None ,
		"deleted_by": None ,
	}
	with store.transaction() as tx:
		_room_for_kit( tx , user_id )
		tx.put( BUCKET_KITS , kit[ "id" ] , kit )
	return kit


def change_kit( store: Store , kit_id: str , change: Callable[ [ Record ] , None ] ) -> Record:
	"""Every edit to a kit or its items: change alters the record in place, and
	raising from it leaves the kit as it was."""

	def mutate( kit: Record ) -> None:
		if kit.get( "deleted_at" ) is not None:
			raise KitMissingError()
		change( kit )
		kit[ "updated_at" ] = to_iso( utc_now() )

	kit = store.update_value( BUCKET_KITS , kit_id , mutate )
	if kit is None:
		raise KitMissingError()
	return kit


def _edit( record: Record , fields: dict[ str , Any ] , expect_rev: int | None ) -> None:
	if expect_rev is not None and record[ "rev" ] != expect_rev:
		raise StaleError()
	record.update( fields )
	record[ "rev" ] += 1


def edit_kit( store: Store , kit_id: str , fields: dict[ str , Any ] , expect_rev: int | None ) -> Record:
	return change_kit( store , kit_id , lambda kit: _edit( kit , fields , expect_rev ) )


def set_checked( store: Store , kit_id: str , day: str | None ) -> Record:
	return change_kit( store , kit_id , lambda kit: kit.update( last_checked_on=day ) )


def duplicate_kit( store: Store , kit: Record , user_id: int , name: str , with_stock: bool ) -> Record:
	"""A new kit with the same items. Without the stock, it is a list to fill:
	the usual case is a second kit like the first."""
	items = [
		new_item( copy.deepcopy( item ) , copy.deepcopy( item[ "lots" ] ) if with_stock else [] )
		for item in live_items( kit )
	]
	return create_kit( store , user_id , { **{ field: kit[ field ] for field in KIT_FIELDS } , "name": name } , items )


def delete_kit( store: Store , kit_id: str , actor_id: int ) -> None:
	change_kit( store , kit_id , lambda kit: mark_deleted( kit , actor_id ) )


def restore_kit( store: Store , kit_id: str , actor_id: int ) -> Record:
	"""Put a deleted kit back; a RestoreError when it cannot be. The people it
	was shared with have it again: their shares go only with the purge."""
	with store.transaction() as tx:
		kit = tx.get( BUCKET_KITS , kit_id )
		if kit is None or kit[ "user_id" ] != actor_id:
			raise RestoreGoneError()
		unmark_deleted( kit , actor_id , False , None )
		_room_for_kit( tx , actor_id )
		tx.put( BUCKET_KITS , kit_id , kit )
	return kit


# ---------------------------------------------------------------------------
# items
# ---------------------------------------------------------------------------


def add_items( store: Store , kit_id: str , items: list[ Record ] ) -> Record:
	def change( kit: Record ) -> None:
		if len( live_items( kit ) ) + len( items ) > ITEMS_MAX:
			raise KitLimitError( "too_many_items" )
		kit[ "items" ].extend( items )

	return change_kit( store , kit_id , change )


def edit_item( store: Store , kit_id: str , item_id: str , fields: dict[ str , Any ] , expect_rev: int | None ) -> Record:
	return change_kit( store , kit_id , lambda kit: _edit( find_item( kit , item_id ) , fields , expect_rev ) )


def set_picture( store: Store , kit_ids: list[ str ] , asin: str , image: str ) -> None:
	"""Keep the picture found for a product on every item in these kits that is
	that product and has none. It is no edit: nothing anyone typed changes, so
	neither does the item's rev."""

	def lacking( kit: Record ) -> list[ Record ]:
		return [ item for item in live_items( kit ) if not item.get( "image" ) and stock.product_of( item ) == asin.upper() ]

	def fill( kit: Record ) -> None:
		for item in lacking( kit ):
			item[ "image" ] = image

	for kit_id in kit_ids:
		kit = get_kit( store , kit_id )
		if kit is not None and lacking( kit ):
			store.update_value( BUCKET_KITS , kit_id , fill )


def move_item( store: Store , kit_id: str , item_id: str , to_kit_id: str ) -> Record:
	"""Put an item in another kit, with its stock and history. The kit it is in
	now; the same one leaves it where it is."""
	with store.transaction() as tx:
		source , target = tx.get( BUCKET_KITS , kit_id ) , tx.get( BUCKET_KITS , to_kit_id )
		if source is None or target is None or source.get( "deleted_at" ) is not None or target.get( "deleted_at" ) is not None:
			raise KitMissingError()
		item = find_item( source , item_id )
		if kit_id == to_kit_id:
			return source
		if len( live_items( target ) ) >= ITEMS_MAX:
			raise KitLimitError( "too_many_items" )
		source[ "items" ] = [ each for each in source[ "items" ] if each[ "id" ] != item_id ]
		target[ "items" ].append( item )
		source[ "updated_at" ] = target[ "updated_at" ] = to_iso( utc_now() )
		tx.put( BUCKET_KITS , kit_id , source )
		tx.put( BUCKET_KITS , to_kit_id , target )
	return target


def copy_item( store: Store , kit_id: str , item_id: str , to_kit_id: str , with_stock: bool ) -> tuple[ Record , str ]:
	"""Put a copy of an item in a kit, with a history of its own: (that kit,
	the copy's id). The original stays as it is."""
	with store.transaction() as tx:
		source , target = tx.get( BUCKET_KITS , kit_id ) , tx.get( BUCKET_KITS , to_kit_id )
		if source is None or target is None or source.get( "deleted_at" ) is not None or target.get( "deleted_at" ) is not None:
			raise KitMissingError()
		item = copy.deepcopy( find_item( source , item_id ) )
		if len( live_items( target ) ) >= ITEMS_MAX:
			raise KitLimitError( "too_many_items" )
		made = new_item( item , item[ "lots" ] if with_stock else [] )
		target[ "items" ].append( made )
		target[ "updated_at" ] = to_iso( utc_now() )
		tx.put( BUCKET_KITS , to_kit_id , target )
	return target , made[ "id" ]


def delete_item( store: Store , kit_id: str , item_id: str , actor_id: int ) -> Record:
	return change_kit( store , kit_id , lambda kit: mark_deleted( find_item( kit , item_id ) , actor_id ) )


def restore_item( store: Store , kit_id: str , item_id: str ) -> Record:
	"""Anyone who may edit the kit may put an item back, whoever deleted it:
	they could as well add it again."""

	def change( kit: Record ) -> None:
		if len( live_items( kit ) ) >= ITEMS_MAX:
			raise KitLimitError( "too_many_items" )
		for item in kit[ "items" ]:
			if item[ "id" ] == item_id:
				unmark_deleted( item , 0 , True , None )
				return
		raise RestoreGoneError()

	return change_kit( store , kit_id , change )


def undo_batch( store: Store , kit_id: str , batch_id: str , actor_id: int ) -> int:
	"""Take back an import: every item it added that is still there."""
	removed = 0

	def change( kit: Record ) -> None:
		nonlocal removed
		for item in live_items( kit ):
			if batch_id and item.get( "batch_id" ) == batch_id:
				mark_deleted( item , actor_id )
				removed += 1

	change_kit( store , kit_id , change )
	return removed


# ---------------------------------------------------------------------------
# stock
# ---------------------------------------------------------------------------


def _record_change( item: Record , kind: str , qty: float , by_name: str , lots: list[ Record ] , order: Record | None ) -> None:
	"""Set an item's lots and order, and note what was there."""
	history = item[ "history" ]
	history.append( {
		"id": encryption.url_token( 12 ) ,
		"at": to_iso( utc_now() ) ,
		"kind": kind ,
		"qty": stock.tidy( qty ) ,
		"by_name": by_name ,
		"before": { "lots": item[ "lots" ] , "order": item.get( "order" ) } ,
	} )
	if len( history ) > HISTORY_MAX:
		del history[ : len( history ) - HISTORY_MAX ]
		item[ "history_trimmed" ] = True
	for entry in history[ : -UNDO_MAX ]:
		entry.pop( "before" , None )
	item[ "lots" ] = lots
	item[ "order" ] = order


def use_item( store: Store , kit_id: str , item_id: str , qty: float , by_name: str , today: date ) -> Record:
	def change( kit: Record ) -> None:
		item = find_item( kit , item_id )
		if stock.tidy( qty ) > stock.total( item[ "lots" ] ):
			raise StockError( "not_enough_stock" )
		_record_change( item , stock.USED , qty , by_name , stock.take( item[ "lots" ] , qty , today ) , item.get( "order" ) )

	return change_kit( store , kit_id , change )


def restock_item( store: Store , kit_id: str , item_id: str , lots: list[ Record ] , by_name: str , received: bool ) -> Record:
	"""Add stock. received also closes the order it came from."""

	def change( kit: Record ) -> None:
		item = find_item( kit , item_id )
		if received and item.get( "order" ) is None:
			raise StockError( "not_on_order" )
		qty = sum( lot[ "qty" ] for lot in lots )
		_record_change( item , stock.RESTOCKED , qty , by_name , make_lots( item[ "lots" ] + lots ) , None if received else item.get( "order" ) )

	return change_kit( store , kit_id , change )


def discard_item( store: Store , kit_id: str , item_id: str , expires_on: str | None , qty: float | None , by_name: str , today: date ) -> Record:
	"""Throw stock out: everything expired, or qty (all of it when None) of the
	lot with this date ("" for the one with none)."""

	def change( kit: Record ) -> None:
		item = find_item( kit , item_id )
		kept: list[ Record ] = []
		gone = 0.0
		for lot in item[ "lots" ]:
			chosen = stock.lot_expired( lot , today ) if expires_on is None else ( lot[ "expires_on" ] or "" ) == expires_on
			out = 0.0 if not chosen else lot[ "qty" ] if qty is None or expires_on is None else min( qty , lot[ "qty" ] )
			gone += out
			if lot[ "qty" ] - out > 0:
				kept.append( { **lot , "qty": stock.tidy( lot[ "qty" ] - out ) } )
		if gone <= 0:
			raise StockError( "nothing_to_discard" )
		_record_change( item , stock.DISCARDED , gone , by_name , kept , item.get( "order" ) )

	return change_kit( store , kit_id , change )


def count_item( store: Store , kit_id: str , item_id: str , lots: list[ Record ] , by_name: str ) -> Record:
	"""Say what is really there: the lots replace the old ones."""

	def change( kit: Record ) -> None:
		made = make_lots( lots )
		_record_change( ( item := find_item( kit , item_id ) ) , stock.CORRECTED , stock.total( made ) , by_name , made , item.get( "order" ) )

	return change_kit( store , kit_id , change )


def undo_stock( store: Store , kit_id: str , item_id: str , entry_id: str ) -> Record:
	"""Take back the newest stock change."""

	def change( kit: Record ) -> None:
		item = find_item( kit , item_id )
		last = item[ "history" ][ -1 ] if item[ "history" ] else None
		if last is None or last[ "id" ] != entry_id or "before" not in last:
			raise StaleError()
		item[ "lots" ] = last[ "before" ][ "lots" ]
		item[ "order" ] = last[ "before" ][ "order" ]
		item[ "history" ].pop()

	return change_kit( store , kit_id , change )


def set_order( store: Store , kit_id: str , item_id: str , order: Record | None ) -> Record:
	return change_kit( store , kit_id , lambda kit: find_item( kit , item_id ).update( order=order ) )


# ---------------------------------------------------------------------------
# leaving
# ---------------------------------------------------------------------------


def purge_kits( store: Store ) -> int:
	"""Drop kits and items deleted past their undo window, and the shares of
	kits that are gone. From the hourly purge."""
	removed = 0
	with store.transaction() as tx:
		alive: set[ str ] = set()
		for key , kit in tx.all( BUCKET_KITS ):
			if deleted_long_ago( kit ):
				tx.delete( BUCKET_KITS , key )
				removed += 1
				continue
			alive.add( kit[ "id" ] )
			kept = [ item for item in kit[ "items" ] if not deleted_long_ago( item ) ]
			if len( kept ) != len( kit[ "items" ] ):
				removed += len( kit[ "items" ] ) - len( kept )
				kit[ "items" ] = kept
				tx.put( BUCKET_KITS , key , kit )
		tx.delete_where( BUCKET_KIT_SHARES , lambda _key , share: share[ "kit_id" ] not in alive )
	return removed


def delete_kits_for_user_tx( tx: Transaction , user_id: int ) -> None:
	"""Inside delete_user: the account's kits, everyone's access to them, and
	its access to other people's."""
	gone = { kit[ "id" ] for _ , kit in tx.all( BUCKET_KITS ) if kit[ "user_id" ] == user_id }
	tx.delete_where( BUCKET_KITS , lambda _key , kit: kit[ "user_id" ] == user_id )
	tx.delete_where( BUCKET_KIT_SHARES , lambda _key , share: share[ "user_id" ] == user_id or share[ "kit_id" ] in gone )


register_user_data_records( "kits" , BUCKET_KITS , name_max=NAME_MAX )
