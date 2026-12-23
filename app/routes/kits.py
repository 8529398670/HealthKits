"""Kits: list, make, read, change, check off, delete, and share. What is in
one is app/routes/kit_items.py. A kit is its maker's; anyone it is not shared
with gets the 404 a kit that does not exist gives (kit_shares.kit_for)."""
from __future__ import annotations

from typing import Annotated , Literal

import msgspec
from msgspec import UNSET , Meta , UnsetType
from starlette.requests import Request

from app.apidocs import PATH , QUERY , Reply , route
from app.apidocs import Request as RequestType
from app.core.logs import KIND_ADMIN
from app.kits import templates
from app.models import kit_shares , kits
from app.routes.admin import OkReply
from app.routes.helpers import Dir , Page , Paged , Refused , get_store , match_rows , sorted_page
from app.routes.kit_shapes import Day , Kit , KitCard , KitID , KitName , allow , card_fields , changed , check_day , kit_view , me , names_in , refusals , today
from app.routes.logs import audit

TAG = "Kits"
Situation = Annotated[ str , Meta( max_length=60 , description="What it is for: car, hiking, power outage." ) ]
Location = Annotated[ str , Meta( max_length=120 , description="Where it is kept." ) ]
Notes = Annotated[ str , Meta( max_length=2000 ) ]


class KitPath( RequestType ):
	kit_id: KitID


class ListKits( Page ):
	q: Annotated[ str , QUERY , Meta( max_length=100 , description="Words in the name, situation or location." ) ] = ""
	sort: Annotated[ Literal[ "name" , "situation" , "location" , "last_checked_on" , "updated_at" ] | Literal[ "" ] , QUERY , Meta( description="Default name." ) ] = ""
	dir: Dir = ""


class KitsReply( Paged ):
	kits: list[ KitCard ]


@route(
	"GET /api/kits" , summary="List kits" , tag=TAG ,
	description="Your kits and the ones shared with you, each with how many of its items have expired, "
	"are expiring, or need buying." ,
	mcp="kits_list" , read_only=True ,
)
def list_kits( request: Request , body: ListKits ) -> KitsReply:
	store = get_store( request )
	names , day = names_in( store ) , today( request )
	rows = [ card_fields( kit , access , names , day ) for kit , access in kit_shares.kits_for( store , me( request ).id ) ]
	page = sorted_page( match_rows( rows , body.q , "name" , "situation" , "location" ) , body.sort , body.dir , body )
	return KitsReply( kits=msgspec.convert( page.pop( "rows" ) , list[ KitCard ] ) , **page )


class TemplatesReply( Reply ):
	templates: list[ templates.KitTemplate ]


@route(
	"GET /api/kit-templates" , summary="List starter kits" , tag=TAG ,
	description="Ready-made lists to start a kit from, each with its items, how many of each, and the "
	"published advice it draws on; not every item comes from it. A starting point, not medical advice." ,
	mcp="kit_templates_list" , read_only=True ,
)
def list_templates( request: Request ) -> TemplatesReply:
	return TemplatesReply( templates=templates.all_templates() )


class CreateKit( RequestType ):
	name: KitName
	situation: Situation = ""
	location: Location = ""
	notes: Notes = ""
	template_id: Annotated[ str , Meta( description="Start with a starter kit's items (kit-templates). Empty: an empty kit." ) ] = ""


def _name( value: str ) -> str:
	if not value.strip():
		raise Refused( 400 , "bad_kit_name" )
	return value.strip()


@route(
	"POST /api/kits" , summary="Make a kit" , tag=TAG , status=201 , errors=( 404 , 409 ) ,
	description="Make a kit, empty or from a starter kit. A starter kit's items come with a target and no "
	"stock: restock each with what you have." ,
	mcp="kits_create" ,
)
def create_kit( request: Request , body: CreateKit ) -> Kit:
	store , user = get_store( request ) , me( request )
	fields = { "name": _name( body.name ) , "situation": body.situation.strip() , "location": body.location.strip() , "notes": body.notes.strip() }
	items = []
	if body.template_id:
		template = templates.find( body.template_id )
		if template is None:
			raise Refused( 404 , "no_such_template" )
		items = [ kits.new_item( templates.item_fields( item ) ) for item in template.items ]
		fields[ "situation" ] = fields[ "situation" ] or template.situation
	with refusals():
		kit = kits.create_kit( store , user.id , fields , items )
	audit( request , KIND_ADMIN , "kit created" , { "kit_id": kit[ "id" ] , "items": len( items ) } )
	changed( request )
	return kit_view( request , kit , kit_shares.OWN )


@route(
	"GET /api/kits/{kit_id}" , summary="Read a kit" , tag=TAG , errors=( 404 , ) ,
	description="A kit and everything in it: each item's lots and dates, how fast it goes, when it runs out, and whether to buy more." ,
	mcp="kits_get" , read_only=True ,
)
def get_kit( request: Request , body: KitPath ) -> Kit:
	with refusals():
		kit , access = allow( request , body.kit_id , kit_shares.VIEW )
	return kit_view( request , kit , access )


class EditKit( RequestType , kw_only=True ):
	kit_id: KitID
	name: KitName | UnsetType = UNSET
	situation: Situation | UnsetType = UNSET
	location: Location | UnsetType = UNSET
	notes: Notes | UnsetType = UNSET
	expect_rev: Annotated[ int | None , Meta( description="The rev you last saw. A kit edited since is refused with 409." ) ] = None


@route(
	"POST /api/kits/{kit_id}" , summary="Change a kit" , tag=TAG , errors=( 403 , 404 , 409 ) ,
	description="Change a kit's name, situation, location or notes. What is left out stays." ,
	mcp="kits_edit" ,
)
def edit_kit( request: Request , body: EditKit ) -> Kit:
	store = get_store( request )
	fields = { name: value.strip() for name in kits.KIT_FIELDS if ( value := getattr( body , name ) ) is not UNSET }
	if "name" in fields:
		_name( fields[ "name" ] )
	with refusals():
		_ , access = allow( request , body.kit_id , kit_shares.EDIT )
		kit = kits.edit_kit( store , body.kit_id , fields , body.expect_rev )
	changed( request )
	return kit_view( request , kit , access )


class DuplicateKit( RequestType ):
	kit_id: KitID
	name: KitName
	with_stock: Annotated[ bool , Meta( description="Copy the quantities and dates too. Default: only the list." ) ] = False


@route(
	"POST /api/kits/{kit_id}/duplicate" , summary="Copy a kit" , tag=TAG , status=201 , errors=( 404 , 409 ) ,
	description="Make a new kit of your own with the same items, such as one more for a second car. Works for a kit shared with you too." ,
	mcp="kits_duplicate" ,
)
def duplicate_kit( request: Request , body: DuplicateKit ) -> Kit:
	store = get_store( request )
	with refusals():
		kit , _ = allow( request , body.kit_id , kit_shares.VIEW )
		made = kits.duplicate_kit( store , kit , me( request ).id , _name( body.name ) , body.with_stock )
	changed( request )
	return kit_view( request , made , kit_shares.OWN )


class CheckKit( RequestType , kw_only=True ):
	kit_id: KitID
	day: Annotated[ Day | None , Meta( description="The day it was checked; null for never." ) ]


@route(
	"POST /api/kits/{kit_id}/checked" , summary="Mark a kit checked" , tag=TAG , errors=( 403 , 404 ) ,
	description="Note the day somebody last went through the kit." ,
	mcp="kits_mark_checked" ,
)
def check_kit( request: Request , body: CheckKit ) -> Kit:
	store = get_store( request )
	check_day( body.day )
	with refusals():
		_ , access = allow( request , body.kit_id , kit_shares.EDIT )
		kit = kits.set_checked( store , body.kit_id , body.day )
	changed( request )
	return kit_view( request , kit , access )


@route(
	"POST /api/kits/{kit_id}/delete" , summary="Delete a kit" , tag=TAG , errors=( 403 , 404 ) ,
	description="Delete one of your own kits and everything in it. It can be restored for 10 minutes." ,
	bulk=True ,
	mcp="kits_delete" , destructive=True ,
)
def delete_kit( request: Request , body: KitPath ) -> OkReply:
	with refusals():
		allow( request , body.kit_id , kit_shares.OWN )
		kits.delete_kit( get_store( request ) , body.kit_id , me( request ).id )
	audit( request , KIND_ADMIN , "kit deleted" , { "kit_id": body.kit_id } )
	changed( request )
	return OkReply( ok=True )


@route(
	"POST /api/kits/{kit_id}/restore" , summary="Restore a deleted kit" , tag=TAG , errors=( 403 , 404 , 409 ) ,
	description="Put back a kit you deleted in the last 10 minutes, with its items and the people it was shared with." ,
	bulk=True ,
	mcp="kits_restore" ,
)
def restore_kit( request: Request , body: KitPath ) -> Kit:
	store = get_store( request )
	with refusals():
		kit = kits.restore_kit( store , body.kit_id , me( request ).id )
	audit( request , KIND_ADMIN , "kit restored" , { "kit_id": body.kit_id } )
	changed( request )
	return kit_view( request , kit , kit_shares.OWN )


class ShareKit( RequestType ):
	kit_id: KitID
	user_id: Annotated[ int , Meta( description="Who, by id (GET /api/team)." ) ]
	access: Annotated[ Literal[ "view" , "edit" ] , Meta( description="view looks; edit also changes items and stock. Neither can share or delete the kit." ) ]


@route(
	"POST /api/kits/{kit_id}/share" , summary="Share a kit" , tag=TAG , errors=( 400 , 403 , 404 ) ,
	description="Let someone open one of your own kits, or change what they may do with it." ,
	mcp="kits_share" ,
)
def share_kit( request: Request , body: ShareKit ) -> Kit:
	store = get_store( request )
	with refusals():
		kit , access = allow( request , body.kit_id , kit_shares.OWN )
		kit_shares.share_kit( store , kit , body.user_id , body.access )
	audit( request , KIND_ADMIN , "kit shared" , { "kit_id": body.kit_id , "user_id": body.user_id , "access": body.access } )
	changed( request )
	return kit_view( request , kit , access )


class UnshareKit( RequestType ):
	kit_id: KitID
	user_id: Annotated[ int , PATH , Meta( description="Who loses access." ) ]


@route(
	"POST /api/kits/{kit_id}/share/{user_id}/remove" , summary="Stop sharing a kit" , tag=TAG , errors=( 403 , 404 ) ,
	description="Take someone's access to your kit away, or give up your own access to one shared with you." ,
	mcp="kits_unshare" ,
)
def unshare_kit( request: Request , body: UnshareKit ) -> OkReply:
	own = body.user_id == me( request ).id
	with refusals():
		allow( request , body.kit_id , kit_shares.VIEW if own else kit_shares.OWN )
		if not kit_shares.unshare_kit( get_store( request ) , body.kit_id , body.user_id ):
			raise Refused( 404 , "not_shared" )
	audit( request , KIND_ADMIN , "kit unshared" , { "kit_id": body.kit_id , "user_id": body.user_id } )
	changed( request )
	return OkReply( ok=True )
