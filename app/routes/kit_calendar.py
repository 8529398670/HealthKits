"""The calendar feed. A calendar app cannot sign in, so the address is the
credential: it reads one person's kit dates and nothing else, and it is kept
out of the logs like a login link (logs._SECRET_PATH_PREFIXES). Making and
ending it needs a browser session, so an API key cannot hand one out."""
from __future__ import annotations

from typing import Annotated

from msgspec import Meta
from starlette.requests import Request
from starlette.responses import Response

from app.apidocs import PATH , PUBLIC , SESSION_ONLY , Reply , route
from app.apidocs import Request as RequestType
from app.core import instances
from app.core.logs import KIND_ADMIN
from app.core.security import bind
from app.kits import calendar
from app.models import calendar_links , kit_shares
from app.routes.admin import OkReply
from app.routes.helpers import DateTime , Refused , get_store
from app.routes.kit_shapes import me , today
from app.routes.logs import audit

TAG = "Calendar"


class CalendarStatus( Reply ):
	created_at: Annotated[ DateTime | None , Meta( description="When your address was made; null when you have none." ) ]


@route(
	"GET /api/calendar-link" , summary="See whether you have a calendar address" , tag=TAG , access=SESSION_ONLY ,
)
def calendar_status( request: Request ) -> CalendarStatus:
	link = calendar_links.get_link( get_store( request ) , me( request ).id )
	return CalendarStatus( created_at=link[ "created_at" ] if link else None )


class CalendarLinkReply( Reply ):
	calendar_path: Annotated[ str , Meta( description="The address, under this server's own. Shown once: only a hash of it is kept." ) ]
	created_at: DateTime


@route(
	"POST /api/calendar-link" , summary="Make a calendar address" , tag=TAG , access=SESSION_ONLY , status=201 ,
	description="A secret address a calendar app can subscribe to for your kits' dates, and those shared with you. It replaces the one you had, which stops working." ,
)
def make_calendar_link( request: Request ) -> CalendarLinkReply:
	credential , link = calendar_links.make_link( get_store( request ) , me( request ).id )
	audit( request , KIND_ADMIN , "calendar link made" , { "link_id": link[ "id" ] } )
	return CalendarLinkReply( calendar_path=f"/calendar/{credential}.ics" , created_at=link[ "created_at" ] )


@route(
	"POST /api/calendar-link/revoke" , summary="Switch your calendar address off" , tag=TAG , access=SESSION_ONLY , errors=( 404 , ) ,
)
def revoke_calendar_link( request: Request ) -> OkReply:
	if not calendar_links.revoke_link( get_store( request ) , me( request ).id ):
		raise Refused( 404 , "no_calendar_link" )
	audit( request , KIND_ADMIN , "calendar link revoked" )
	return OkReply( ok=True )


class ReadCalendar( RequestType ):
	credential: Annotated[ str , PATH , Meta( max_length=300 , description="<scope>.<id>.<secret>.ics" ) ]


@route(
	"GET /calendar/{credential}" , summary="Read a calendar" , tag=TAG , access=PUBLIC , errors=( 404 , ) , reply_type="text/calendar" ,
	reply_description="An iCalendar file: when each lot expires, and when each item is expected to run out." ,
)
def read_calendar( request: Request , body: ReadCalendar ) -> Response:
	credential = body.credential.removesuffix( ".ics" )
	try:
		store = bind( request , credential )
	except ( instances.Unknown , instances.Offline ):
		raise Refused( 404 , "not found" ) from None
	user = calendar_links.user_of( store , credential )
	if user is None:
		raise Refused( 404 , "not found" )
	language = request.app.state.language
	words = { key: language.get( f"calendar.event_{key}" ) or "{item}" for key in ( "expires" , "runs_out" , "detail" ) }
	text = calendar.feed( language.get( "calendar.name" ) or language.get( "app.title" ) , [ kit for kit , _ in kit_shares.kits_for( store , user.id ) ] , today( request ) , words )
	return Response( text , media_type="text/calendar; charset=utf-8" , headers={ "Cache-Control": "private, no-store" , "X-Robots-Tag": "noindex" , "Content-Disposition": 'inline; filename="health-kits.ics"' } )
