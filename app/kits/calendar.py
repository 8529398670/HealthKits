"""Someone's kit dates as an iCalendar file (RFC 5545), for a calendar app to
subscribe to."""
from __future__ import annotations

from datetime import date , datetime , timedelta , timezone

from app.core.db import Record
from app.kits import stock
from app.models import from_iso
from app.models.kits import live_items

# Days before an expiration that a reminder is asked for. Many calendar apps
# drop the reminders of a calendar someone subscribes to.
REMINDERS = ( 30 , 7 )


def _escape( text: str ) -> str:
	text = text.replace( "\\" , "\\\\" ).replace( ";" , "\\;" ).replace( "," , "\\," )
	return "\\n".join( " ".join( line.split() ) for line in text.splitlines() )


def _fold( line: str ) -> str:
	"""A line is at most 75 bytes; the rest goes on lines that start with a
	space. Cut between characters, never inside one."""
	parts , current , size = [] , "" , 0
	for char in line:
		width = len( char.encode( "utf-8" ) )
		if size + width > 74:
			parts.append( current )
			current , size = "" , 0
		current += char
		size += width
	return "\r\n ".join( [ *parts , current ] )


def _event( uid: str , stamp: datetime , day: date , title: str , detail: str , reminders: tuple[ int , ... ] ) -> list[ str ]:
	lines = [
		"BEGIN:VEVENT" ,
		f"UID:{uid}" ,
		f"DTSTAMP:{stamp.astimezone( timezone.utc ):%Y%m%dT%H%M%SZ}" ,
		f"DTSTART;VALUE=DATE:{day:%Y%m%d}" ,
		f"DTEND;VALUE=DATE:{day + timedelta( days=1 ):%Y%m%d}" ,
		"TRANSP:TRANSPARENT" ,
		f"SUMMARY:{_escape( title )}" ,
		f"DESCRIPTION:{_escape( detail )}" ,
	]
	for days in reminders:
		lines += [ "BEGIN:VALARM" , "ACTION:DISPLAY" , f"TRIGGER:-P{days}D" , f"DESCRIPTION:{_escape( title )}" , "END:VALARM" ]
	return [ *lines , "END:VEVENT" ]


def amount( quantity: float , unit: str ) -> str:
	return f"{quantity:g} {unit}".strip()


def feed( name: str , kits: list[ Record ] , today: date , words: dict[ str , str ] ) -> str:
	"""words are the titles, from language.yaml: expires, runs_out and detail,
	with {item}, {kit} and {amount} in them."""
	lines = [ "BEGIN:VCALENDAR" , "VERSION:2.0" , "PRODID:-//health-kits//EN" , "CALSCALE:GREGORIAN" , "METHOD:PUBLISH" , f"X-WR-CALNAME:{_escape( name )}" , "REFRESH-INTERVAL;VALUE=DURATION:PT12H" , "X-PUBLISHED-TTL:PT12H" ]

	def say( key: str , **values: str ) -> str:
		text = words[ key ]
		for field , value in values.items():
			text = text.replace( "{" + field + "}" , value )
		return text

	for kit in kits:
		stamp = from_iso( kit[ "updated_at" ] )
		assert stamp is not None
		for item in live_items( kit ):
			values = { "item": item[ "name" ] , "kit": kit[ "name" ] }
			for lot in item[ "lots" ]:
				day = stock.lot_date( lot )
				if day is not None:
					detail = say( "detail" , amount=amount( lot[ "qty" ] , item[ "unit" ] ) , **values )
					lines += _event( f"expires-{item[ 'id' ]}-{day:%Y%m%d}@health-kits" , stamp , day , say( "expires" , **values ) , detail , REMINDERS )
			rate , _ = stock.use_rate( item , today )
			out = stock.runs_out_on( item , rate , today )
			if out is not None and stock.usable( item , today ) > 0:
				detail = say( "detail" , amount=amount( stock.usable( item , today ) , item[ "unit" ] ) , **values )
				lines += _event( f"runs-out-{item[ 'id' ]}@health-kits" , stamp , out , say( "runs_out" , **values ) , detail , () )
	lines.append( "END:VCALENDAR" )
	return "".join( _fold( line ) + "\r\n" for line in lines )
