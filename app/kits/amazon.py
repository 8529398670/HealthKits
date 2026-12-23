"""Reads one page of a public Amazon list, for the Import screen. The browser
cannot (another site's page is closed to it), so the server fetches the page
and the browser finds the items in it.

The address comes from a person, so this is a request made from inside the
network, and it is held to Amazon: https only, a host in HOSTS on every
redirect, and never a private address. Each connection resolves its host,
refuses anything not public, and connects to the address it checked, so a DNS
answer that changes in between cannot slip through.

Amazon may answer with a robot check or a sign-in page. That is its answer:
it is reported as such, and nothing here tries to get past it.
"""
from __future__ import annotations

import http.client
import ipaddress
import socket
import ssl
import threading
import time
import urllib.error
import urllib.parse
import urllib.request
from collections import deque
from typing import Any

# The stores, and Amazon's own short links to them.
STORES = (
	"amazon.com" , "amazon.ca" , "amazon.com.mx" , "amazon.com.br" , "amazon.co.uk" , "amazon.de" , "amazon.fr" , "amazon.it" ,
	"amazon.es" , "amazon.nl" , "amazon.se" , "amazon.pl" , "amazon.com.be" , "amazon.ie" , "amazon.com.tr" , "amazon.ae" ,
	"amazon.sa" , "amazon.eg" , "amazon.in" , "amazon.sg" , "amazon.com.au" , "amazon.co.jp" ,
)
HOSTS = frozenset( { f"{prefix}{store}" for store in STORES for prefix in ( "" , "www." , "smile." ) } | { "a.co" , "amzn.to" , "amzn.com" , "www.amzn.com" } )

MAX_BYTES = 4 * 1024 * 1024
MAX_REDIRECTS = 4
CONNECT_SECONDS = 10.0
TOTAL_SECONDS = 25.0
# One request a second to Amazon from the whole server, and no queue longer
# than this.
GAP_SECONDS = 1.0
WAIT_SECONDS = 15.0
# A list is at most 20 pages, so this is a few lists.
PAGES_PER_WINDOW = 60
WINDOW_SECONDS = 600.0

HEADERS = {
	"User-Agent": "Mozilla/5.0 (compatible; list-import/1.0)" ,
	"Accept": "text/html" ,
	"Accept-Language": "en-US,en;q=0.9" ,
	"Accept-Encoding": "identity" ,
}
ROBOT_CHECK = ( "validatecaptcha" , "opfcaptcha" , "api-services-support@amazon.com" , "enter the characters you see below" , "continue shopping</button>" )


class AmazonError( Exception ):
	"""Why there is no page. The message is an error code language.yaml
	words."""


def check_address( address: str ) -> str:
	"""The address, or an AmazonError for one that is not Amazon's."""
	try:
		parts = urllib.parse.urlsplit( address.strip() )
		port = parts.port
	except ValueError:
		raise AmazonError( "not_amazon" ) from None
	if parts.scheme != "https" or ( parts.hostname or "" ).lower() not in HOSTS or port not in ( None , 443 ) or parts.username or parts.password:
		raise AmazonError( "not_amazon" )
	# urllib sends the path as it stands, so nothing that could end the
	# request line is let through.
	path = urllib.parse.quote( parts.path or "/" , safe="/%:@!$&'()*+,;=~-._" )
	query = urllib.parse.quote( parts.query , safe="/%:@!$&'()*+,;=~-._?" )
	return urllib.parse.urlunsplit( ( "https" , parts.hostname , path , query , "" ) )


def _public_address( host: str , port: int ) -> tuple[ int , str ]:
	infos = socket.getaddrinfo( host , port , type=socket.SOCK_STREAM )
	for info in infos:
		address = ipaddress.ip_address( str( info[ 4 ][ 0 ] ).split( "%" , 1 )[ 0 ] )
		if isinstance( address , ipaddress.IPv6Address ) and address.ipv4_mapped is not None:
			address = address.ipv4_mapped
		if not address.is_global or address.is_multicast:
			raise AmazonError( "not_amazon" )
	if not infos:
		raise OSError( "no address" )
	return infos[ 0 ][ 0 ] , str( infos[ 0 ][ 4 ][ 0 ] )


class _PinnedConnection( http.client.HTTPSConnection ):
	"""Connects to the address it checked; the certificate is still checked
	against the name."""

	def connect( self ) -> None:
		family , address = _public_address( self.host , self.port )
		sock = socket.socket( family , socket.SOCK_STREAM )
		sock.settimeout( CONNECT_SECONDS )
		try:
			sock.connect( ( address , self.port ) )
			self.sock = _CONTEXT.wrap_socket( sock , server_hostname=self.host )
		except BaseException:
			sock.close()
			raise


_CONTEXT = ssl.create_default_context()


class _Handler( urllib.request.HTTPSHandler ):
	def https_open( self , req: urllib.request.Request ) -> http.client.HTTPResponse:
		return self.do_open( _PinnedConnection , req )


class _Redirects( urllib.request.HTTPRedirectHandler ):
	max_redirections = MAX_REDIRECTS

	def redirect_request( self , req: Any , fp: Any , code: int , msg: str , headers: Any , newurl: str ) -> Any:
		return super().redirect_request( req , fp , code , msg , headers , check_address( newurl ) )


# No plain http, file or ftp handler: this opener speaks https and nothing else.
_OPENER = urllib.request.OpenerDirector()
for _handler in ( _Handler() , _Redirects() , urllib.request.HTTPDefaultErrorHandler() , urllib.request.HTTPErrorProcessor() ):
	_OPENER.add_handler( _handler )


class _Pace:
	"""A second between requests to Amazon, and so many per person."""

	def __init__( self ) -> None:
		self._lock = threading.Lock()
		self._next = 0.0
		self._asked: dict[ str , deque[ float ] ] = {}

	def wait( self , who: str ) -> None:
		now = time.monotonic()
		with self._lock:
			for key in [ key for key , times in self._asked.items() if now - times[ -1 ] > WINDOW_SECONDS ]:
				del self._asked[ key ]
			mine = self._asked.setdefault( who , deque( maxlen=PAGES_PER_WINDOW ) )
			due = max( self._next , now )
			if ( len( mine ) == PAGES_PER_WINDOW and now - mine[ 0 ] < WINDOW_SECONDS ) or due - now > WAIT_SECONDS:
				raise AmazonError( "amazon_wait" )
			mine.append( now )
			self._next = due + GAP_SECONDS
		time.sleep( max( due - now , 0 ) )


_PACE = _Pace()


def fetch( address: str , who: str ) -> tuple[ str , str ]:
	"""(the address it ended at, the page). An AmazonError when Amazon would
	not give it."""
	request = urllib.request.Request( check_address( address ) , headers=HEADERS )
	_PACE.wait( who )
	deadline = time.monotonic() + TOTAL_SECONDS
	try:
		with _OPENER.open( request , timeout=CONNECT_SECONDS ) as response:
			ended = response.geturl()
			body = bytearray()
			while chunk := response.read1( 65536 ):
				body += chunk
				if len( body ) > MAX_BYTES:
					raise AmazonError( "amazon_too_large" )
				if time.monotonic() > deadline:
					raise AmazonError( "amazon_unreachable" )
	except urllib.error.HTTPError as error:
		error.close()
		raise AmazonError( "amazon_not_found" if error.code in ( 404 , 410 ) else "amazon_refused" ) from None
	except ( OSError , http.client.HTTPException , ValueError ):
		raise AmazonError( "amazon_unreachable" ) from None
	page = body.decode( "utf-8" , "replace" )
	if urllib.parse.urlsplit( ended ).path.startswith( "/ap/" ):
		raise AmazonError( "amazon_sign_in" )
	head = page[ :200_000 ].lower()
	if any( sign in head for sign in ROBOT_CHECK ):
		raise AmazonError( "amazon_refused" )
	return ended , page
