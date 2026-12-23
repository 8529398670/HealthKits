"""Importing a list into a kit. The browser reads the file, page or text and
shows what it found; these say which kit each row belongs in, save the rows
someone kept, take an import back as one step, and fetch an Amazon or Walmart list the browser cannot fetch itself."""
from __future__ import annotations

import asyncio
from typing import Annotated , Literal

from msgspec import Meta
from starlette.requests import Request
from starlette.responses import Response

from app.apidocs import PATH , QUERY , Reply , route
from app.apidocs import Request as RequestType
from app.core import encryption
from app.core.logs import KIND_ADMIN
from app.core.security import scope_from
from app.kits import sorting , stores
from app.models import kit_shares , kits
from app.routes.helpers import Refused , get_store , run
from app.routes.kit_shapes import IMAGE_PATTERN , ItemName , KitID , NewItem , allow , changed , fields_from , lots_from , me , refusals
from app.routes.logs import audit

TAG = "Kit import"


class SortItem( RequestType ):
	name: ItemName
	category: Annotated[ str , Meta( max_length=60 ) ] = ""
	asin: Annotated[ str , Meta( max_length=20 , description="Its Amazon product number, if known." ) ] = ""


class SortItems( RequestType ):
	items: Annotated[ list[ SortItem ] , Meta( min_length=1 , max_length=1000 ) ]


class SortedItem( Reply ):
	name: str
	kit_id: Annotated[ str | None , Meta( description="The kit it fits. null: none of them, so new_kit." ) ]
	kit_name: str
	new_kit: Annotated[ str , Meta( description="A name for a new kit, the same for all that belong together. Empty when kit_id is set." ) ]
	reason: Annotated[
		Literal[ "same_item" , "similar_item" , "kit_topic" , "new_kit" , "no_match" ] ,
		Meta( description="same_item: the kit lists it already. similar_item: it lists something like it. kit_topic: the kit is for, or "
		"mostly holds, that kind of thing. new_kit: a known kind no kit fits. no_match: not a kind this app knows." ) ,
	]
	like: Annotated[ str , Meta( description="The item in that kit it is like, for the first two reasons." ) ]
	sure: Annotated[ bool , Meta( description="false: a weak match, or another kit fits about as well. Worth a look." ) ]
	in_kits: Annotated[ list[ str ] , Meta( description="The ids of the kits that list this very item already." ) ]


class SortReply( Reply ):
	items: Annotated[ list[ SortedItem ] , Meta( description="One for each item sent, in the same order." ) ]


@route(
	"POST /api/import/sort" , summary="Suggest kits for items" , tag=TAG ,
	description="Which of the kits you can change each item belongs in, or a new kit to make for it, going by the names of the kits and "
	"what is in them. It saves nothing: make the new kits (POST /api/kits), then import each kit's items into it. It matches words, "
	"so use your own judgment where sure is false." ,
	mcp="kit_items_suggest_kits" , read_only=True ,
)
def sort_import( request: Request , body: SortItems ) -> SortReply:
	mine = [ ( kit , kits.live_items( kit ) ) for kit , access in kit_shares.kits_for( get_store( request ) , me( request ).id ) if access != kit_shares.VIEW ]
	names = { kit[ "id" ]: kit[ "name" ] for kit , _ in mine }
	placed = sorting.sort_items( [ { "name": item.name , "category": item.category , "asin": item.asin } for item in body.items ] , mine )
	return SortReply( items=[
		SortedItem(
			name=item.name , kit_id=place.kit_id , kit_name=names.get( place.kit_id or "" , "" ) , new_kit=place.new_kit ,
			reason=place.reason , like=place.like , sure=place.sure , in_kits=place.in_kits ,
		)
		for item , place in zip( body.items , placed , strict=True )
	] )


class ImportItems( RequestType ):
	kit_id: KitID
	items: Annotated[ list[ NewItem ] , Meta( min_length=1 , max_length=200 ) ]
	batch_id: Annotated[ str , Meta( pattern=r"^[A-Za-z0-9_-]{0,40}$" , description="For a list over 200: the batch_id the first call answered with, so one undo takes back all of it." ) ] = ""


class ImportReply( Reply ):
	batch_id: Annotated[ str , Meta( description="Takes the whole import back (the undo route)." ) ]
	added: int


@route(
	"POST /api/kits/{kit_id}/import" , summary="Add many items" , tag=TAG , status=201 , errors=( 400 , 403 , 404 , 409 ) ,
	description="Add up to 200 items at once, as one import that can be undone in one step. Leave expires_on null for a date you do not have: never guess one." ,
	mcp="kit_items_import" ,
)
def import_items( request: Request , body: ImportItems ) -> ImportReply:
	batch_id = body.batch_id or encryption.url_token( 12 )
	with refusals():
		allow( request , body.kit_id , kit_shares.EDIT )
		items = [ kits.new_item( fields_from( item ) , lots_from( item.lots ) , batch_id ) for item in body.items ]
		kits.add_items( get_store( request ) , body.kit_id , items )
	audit( request , KIND_ADMIN , "items imported" , { "kit_id": body.kit_id , "items": len( items ) } )
	changed( request )
	return ImportReply( batch_id=batch_id , added=len( items ) )


class UndoImport( RequestType ):
	kit_id: KitID
	batch_id: Annotated[ str , PATH , Meta( description="The batch_id the import answered with." ) ]


class UndoImportReply( Reply ):
	removed: int


@route(
	"POST /api/kits/{kit_id}/import/{batch_id}/undo" , summary="Undo an import" , tag=TAG , errors=( 403 , 404 ) ,
	description="Remove every item an import added that is still in the kit." ,
	mcp="kit_items_undo_import" , destructive=True ,
)
def undo_import( request: Request , body: UndoImport ) -> UndoImportReply:
	with refusals():
		allow( request , body.kit_id , kit_shares.EDIT )
		removed = kits.undo_batch( get_store( request ) , body.kit_id , body.batch_id , me( request ).id )
	if removed == 0:
		raise Refused( 404 , "no_such_import" )
	audit( request , KIND_ADMIN , "import undone" , { "kit_id": body.kit_id , "items": removed } )
	changed( request )
	return UndoImportReply( removed=removed )


class StorePage( RequestType ):
	url: Annotated[ str , Meta( min_length=1 , max_length=2000 , description="A public list's address, or its next page's." ) ]


class StorePageReply( Reply ):
	url: Annotated[ str , Meta( description="Where the address led." ) ]
	html: str


@route(
	"POST /api/import/page" , summary="Fetch a store's list page" , tag=TAG , errors=( 400 , 409 ) ,
	description="One page of a public Amazon or Walmart list, as the store sent it, for the Import screen to read. Only those stores' own "
	"addresses. 409 when the store will not show it: a robot check, a private list, a sign-in page." ,
	mcp_http="it hands back a raw web page for the Import screen to read; kit_items_import takes the items themselves" ,
)
def fetch_store_page( request: Request , body: StorePage ) -> StorePageReply:
	try:
		url , html = stores.fetch( body.url , f"{scope_from( request )}:{me( request ).id}" )
	except stores.StoreError as refusal:
		raise Refused( 400 if str( refusal ) == "not_a_store" else 409 , str( refusal ) ) from None
	return StorePageReply( url=url , html=html )


# How many pictures are fetched at once, and how many product pages are read to
# find one; the rest wait their turn.
_PICTURES = asyncio.Semaphore( 8 )
_PRODUCT_PAGES = asyncio.Semaphore( 3 )


class ItemPicture( RequestType ):
	image: Annotated[ str , QUERY , Meta( pattern=IMAGE_PATTERN , description="An item's image. Tried first." ) ] = ""
	asin: Annotated[ str , QUERY , Meta( pattern=r"^([A-Za-z0-9]{10})?$" , description="An item's asin, for one with no image. Where Amazon has no picture by number, its product page is read for one." ) ] = ""
	size: Annotated[ Literal[ "small" , "large" ] , QUERY , Meta( description="At most 160 or 1000 pixels a side." ) ] = "small"


async def _picture( image: str , asin: str , size: str ) -> tuple[ bytes , str ]:
	async with _PICTURES:
		return await run( stores.fetch_picture , image , asin , size )


def _find_picture( request: Request , asin: str ) -> str:
	store , user_id = get_store( request ) , me( request ).id
	image = stores.find_picture( asin , f"{scope_from( request )}:{user_id}" )
	kits.set_picture( store , [ kit[ "id" ] for kit , access in kit_shares.kits_for( store , user_id ) if access != kit_shares.VIEW ] , asin , image )
	return image


@route(
	"GET /api/item-picture" , summary="Get an item's picture" , tag=TAG , errors=( 404 , 409 ) , reply_type="image/*" ,
	reply_description="The picture, a JPEG or PNG" ,
	description="The picture of a product, fetched from the image host of Amazon, Walmart, Target or Costco, which so never sees who is looking. One found on an Amazon product page is kept on the items you can change that are that product. 404 when there is none. "
	"Counts against server.rate_limit_upload_max." ,
	mcp_http="it answers with the bytes of a picture, for the rows on the screen" ,
)
async def item_picture( request: Request , body: ItemPicture ) -> Response:
	if not body.image and not body.asin:
		raise Refused( 404 , "no_picture" )
	try:
		try:
			picture , kind = await _picture( body.image , body.asin , body.size )
		except stores.StoreError as refusal:
			if str( refusal ) != "no_picture" or not body.asin:
				raise
			async with _PRODUCT_PAGES:
				image = await run( _find_picture , request , body.asin )
			picture , kind = await _picture( image , "" , body.size )
	except stores.StoreError as refusal:
		raise Refused( 404 if str( refusal ) == "no_picture" else 409 , str( refusal ) ) from None
	return Response( picture , media_type=kind , headers={ "Cache-Control": "private, max-age=2592000" } )
