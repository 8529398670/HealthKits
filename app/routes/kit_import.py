"""Importing a list into a kit. The browser reads the file, page or text and
shows what it found; these save the rows someone kept, take an import back as
one step, and fetch an Amazon list the browser cannot fetch itself."""
from __future__ import annotations

from typing import Annotated

from msgspec import Meta
from starlette.requests import Request

from app.apidocs import PATH , Reply , route
from app.apidocs import Request as RequestType
from app.core import encryption
from app.core.logs import KIND_ADMIN
from app.core.security import scope_from
from app.kits import amazon
from app.models import kit_shares , kits
from app.routes.helpers import Refused , get_store
from app.routes.kit_shapes import KitID , NewItem , allow , changed , fields_from , lots_from , me , refusals
from app.routes.logs import audit

TAG = "Kit import"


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


class AmazonPage( RequestType ):
	url: Annotated[ str , Meta( min_length=1 , max_length=2000 , description="A public list's address, or its next page's." ) ]


class AmazonPageReply( Reply ):
	url: Annotated[ str , Meta( description="Where the address led." ) ]
	html: str


@route(
	"POST /api/import/amazon" , summary="Fetch an Amazon list page" , tag=TAG , errors=( 400 , 409 ) ,
	description="One page of a public Amazon list, as Amazon sent it, for the Import screen to read. Only Amazon's own "
	"addresses. 409 when Amazon will not show it: a robot check, a private list, a sign-in page." ,
	mcp_http="it hands back a raw web page for the Import screen to read; kit_items_import takes the items themselves" ,
)
def fetch_amazon_page( request: Request , body: AmazonPage ) -> AmazonPageReply:
	try:
		url , html = amazon.fetch( body.url , f"{scope_from( request )}:{me( request ).id}" )
	except amazon.AmazonError as refusal:
		raise Refused( 400 if str( refusal ) == "not_amazon" else 409 , str( refusal ) ) from None
	return AmazonPageReply( url=url , html=html )
