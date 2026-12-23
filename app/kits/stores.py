"""Reads one page of a public Amazon or Walmart list, for the Import screen, and the
picture of one product, for the rows (fetch_picture, and find_picture for a
product whose picture only its own Amazon page names). The browser
cannot (another site's page is closed to it), so the server fetches the page
and the browser finds the items in it.

The address comes from a person, so this is a request made from inside the
network, and it is held to those stores: https only, a host in HOSTS on every
redirect, and never a private address. Each connection resolves its host,
refuses anything not public, and connects to the address it checked, so a DNS
answer that changes in between cannot slip through.

A store may answer with a robot check or a sign-in page. That is its answer:
it is reported as such, and nothing here tries to get past it.
"""
from __future__ import annotations

import http.client
import ipaddress
import re
import socket
import ssl
import threading
import time
import urllib.error
import urllib.parse
import urllib.request
from collections import deque
from typing import Any

# Amazon's stores and its own short links to them, and Walmart.
STORES = (
	"amazon.com" , "amazon.ca" , "amazon.com.mx" , "amazon.com.br" , "amazon.co.uk" , "amazon.de" , "amazon.fr" , "amazon.it" ,
	"amazon.es" , "amazon.nl" , "amazon.se" , "amazon.pl" , "amazon.com.be" , "amazon.ie" , "amazon.com.tr" , "amazon.ae" ,
	"amazon.sa" , "amazon.eg" , "amazon.in" , "amazon.sg" , "amazon.com.au" , "amazon.co.jp" ,
)
HOSTS = frozenset( { f"{prefix}{store}" for store in STORES for prefix in ( "" , "www." , "smile." ) } | { "a.co" , "amzn.to" , "amzn.com" , "www.amzn.com" , "walmart.com" , "www.walmart.com" } )

MAX_BYTES = 4 * 1024 * 1024
MAX_REDIRECTS = 4
CONNECT_SECONDS = 10.0
TOTAL_SECONDS = 25.0
# One request a second to the stores from the whole server, and no queue longer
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
ROBOT_CHECK = ( "validatecaptcha" , "opfcaptcha" , "api-services-support@amazon.com" , "enter the characters you see below" , "continue shopping</button>" , "<title>robot or human" )
# Where a store sends someone it wants signed in.
SIGN_IN_HOSTS = frozenset( { "identity.walmart.com" } )


# Pictures come from the stores' image hosts, which are not paced like the pages.
AMAZON_PICTURES = "https://m.media-amazon.com"
WALMART_PICTURES = "https://i5.walmartimages.com"
# How Walmart names a picture, where Amazon has a short id.
WALMART_PICTURE = re.compile( r"[0-9a-f-]{36}\.[0-9a-f]{32}\.(jpeg|jpg|png|webp)" )
TARGET_PICTURES = "https://target.scene7.com"
TARGET_PICTURE = re.compile( r"GUEST_[0-9a-f-]{36}" )
COSTCO_PICTURES = "https://gdx-assets.costco.com"
# Costco's id is only a number, so the app puts the store's name before it.
COSTCO_PICTURE = re.compile( r"costco_([0-9a-f-]{36})" )
PICTURE_SIZES = { "small": 160 , "large": 1000 }
PICTURE_MAX_BYTES = 3 * 1024 * 1024
# An Amazon product page's main picture: the end of its <img>, whose id comes
# late in it, and the addresses in it, the largest picture's first.
MAIN_PICTURE = re.compile( rb'id="(?:landingImage|imgBlkFront|ebooksImgBlkFront)"[^>]*>' )
MAIN_PICTURE_MAX = 16 * 1024
_PICTURE_ID = r"https://[a-z0-9.-]+-amazon\.com/images/I/([A-Za-z0-9][A-Za-z0-9+-]{7,19})\."
MAIN_PICTURE_IDS = tuple( re.compile( start + _PICTURE_ID ) for start in ( r'data-old-hires="' , r'data-a-dynamic-image="\{&quot;' , r'src="' ) )
# How long a product page with no picture is not asked for again, and how long
# no product page is after Amazon refused one.
NONE_SECONDS = 24 * 3600.0
REFUSED_SECONDS = 600.0
FOUND_MAX = 5000
# How each kind of picture starts. The type sent on is the one its bytes show.
PICTURE_KINDS = ( ( b"\xff\xd8\xff" , "image/jpeg" ) , ( b"\x89PNG\r\n\x1a\n" , "image/png" ) , ( b"RIFF" , "image/webp" ) )


class StoreError( Exception ):
	"""Why there is no page. The message is an error code language.yaml
	words."""


def check_address( address: str ) -> str:
	"""The address, or an StoreError for one that is not a store's."""
	try:
		parts = urllib.parse.urlsplit( address.strip() )
		port = parts.port
	except ValueError:
		raise StoreError( "not_a_store" ) from None
	if parts.scheme != "https" or ( parts.hostname or "" ).lower() not in HOSTS or port not in ( None , 443 ) or parts.username or parts.password:
		raise StoreError( "not_a_store" )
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
			raise StoreError( "not_a_store" )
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
		if urllib.parse.urlsplit( newurl ).hostname in SIGN_IN_HOSTS:
			raise StoreError( "store_sign_in" )
		return super().redirect_request( req , fp , code , msg , headers , check_address( newurl ) )


# No plain http, file or ftp handler: this opener speaks https and nothing else.
_OPENER = urllib.request.OpenerDirector()
for _handler in ( _Handler() , _Redirects() , urllib.request.HTTPDefaultErrorHandler() , urllib.request.HTTPErrorProcessor() ):
	_OPENER.add_handler( _handler )


# The same, and it follows no redirect: a picture's address is built here.
_PICTURE_OPENER = urllib.request.OpenerDirector()
for _handler in ( _Handler() , urllib.request.HTTPDefaultErrorHandler() , urllib.request.HTTPErrorProcessor() ):
	_PICTURE_OPENER.add_handler( _handler )


class _Pace:
	"""A second between requests to the stores, and so many per person."""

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
				raise StoreError( "store_wait" )
			mine.append( now )
			self._next = due + GAP_SECONDS
		time.sleep( max( due - now , 0 ) )


_PACE = _Pace()


def fetch( address: str , who: str , until: re.Pattern[ bytes ] | None = None ) -> tuple[ str , str ]:
	"""(the address it ended at, the page). A StoreError when the store would
	not give it. With until, the page is read only as far as its first match."""
	request = urllib.request.Request( check_address( address ) , headers=HEADERS )
	_PACE.wait( who )
	deadline = time.monotonic() + TOTAL_SECONDS
	try:
		with _OPENER.open( request , timeout=CONNECT_SECONDS ) as response:
			ended = response.geturl()
			body = bytearray()
			while chunk := response.read1( 65536 ):
				body += chunk
				if until is not None and until.search( body , max( len( body ) - len( chunk ) - MAIN_PICTURE_MAX , 0 ) ):
					break
				if len( body ) > MAX_BYTES:
					raise StoreError( "store_too_large" )
				if time.monotonic() > deadline:
					raise StoreError( "store_unreachable" )
	except urllib.error.HTTPError as error:
		error.close()
		raise StoreError( "store_not_found" if error.code in ( 404 , 410 ) else "store_refused" ) from None
	except ( OSError , http.client.HTTPException , ValueError ):
		raise StoreError( "store_unreachable" ) from None
	page = body.decode( "utf-8" , "replace" )
	path = urllib.parse.urlsplit( ended ).path
	if path.startswith( ( "/ap/" , "/account/login" ) ):
		raise StoreError( "store_sign_in" )
	if path.startswith( "/blocked" ):
		raise StoreError( "store_refused" )
	head = page[ :200_000 ].lower()
	if any( sign in head for sign in ROBOT_CHECK ):
		raise StoreError( "store_refused" )
	return ended , page


def main_picture( page: str ) -> str:
	"""The store's id for the main picture on an Amazon product page, or ""."""
	raw = page.encode()
	found = MAIN_PICTURE.search( raw )
	if found is None:
		return ""
	start = raw.rfind( b"<img" , max( found.start() - MAIN_PICTURE_MAX , 0 ) , found.start() )
	tag = raw[ start:found.end() ].decode( "utf-8" , "replace" ) if start >= 0 else ""
	return next( ( match[ 1 ] for pattern in MAIN_PICTURE_IDS if ( match := pattern.search( tag ) ) ) , "" )


class _Found:
	"""What product pages said lately, so none is asked for twice."""

	def __init__( self ) -> None:
		self._lock = threading.Lock()
		self._images: dict[ str , tuple[ str , float ] ] = {}
		self._refused_until = 0.0

	def get( self , asin: str ) -> str | None:
		"""The picture's id, "" for a page known to have none, None for a page
		not read yet."""
		now = time.monotonic()
		with self._lock:
			image , read_at = self._images.get( asin , ( "" , -NONE_SECONDS ) )
			if image or now - read_at < NONE_SECONDS:
				return image
			if now < self._refused_until:
				raise StoreError( "store_refused" )
		return None

	def put( self , asin: str , image: str ) -> None:
		with self._lock:
			if len( self._images ) >= FOUND_MAX:
				self._images.clear()
			self._images[ asin ] = ( image , time.monotonic() )

	def refused( self ) -> None:
		with self._lock:
			self._refused_until = time.monotonic() + REFUSED_SECONDS


_FOUND = _Found()


def find_picture( asin: str , who: str ) -> str:
	"""The store's id for a product's picture, read off its Amazon page: for the
	many products Amazon has no picture of by number. A StoreError "no_picture"
	when the page has none."""
	asin = asin.upper()
	image = _FOUND.get( asin )
	if image is None:
		try:
			image = main_picture( fetch( f"https://www.amazon.com/dp/{urllib.parse.quote( asin , safe='' )}" , f"picture:{who}" , MAIN_PICTURE )[ 1 ] )
		except StoreError as refusal:
			if str( refusal ) in ( "store_refused" , "store_sign_in" ):
				_FOUND.refused()
			if str( refusal ) != "store_not_found":
				raise
			image = ""
		_FOUND.put( asin , image )
	if not image:
		raise StoreError( "no_picture" )
	return image


def fetch_picture( image: str , asin: str , size: str ) -> tuple[ bytes , str ]:
	"""(the picture, its type), by the store's id for the picture or, without
	one, by Amazon's number for the product. A StoreError "no_picture" when there is
	none: for a product number Amazon does not know, it answers a 1 pixel GIF."""
	width = PICTURE_SIZES[ size ]
	if WALMART_PICTURE.fullmatch( image ):
		address = f"{WALMART_PICTURES}/asr/{image}?odnHeight={width}&odnWidth={width}&odnBg=FFFFFF"
	elif TARGET_PICTURE.fullmatch( image ):
		address = f"{TARGET_PICTURES}/is/image/Target/{image}?wid={width}&hei={width}&fmt=jpeg&qlt=80"
	elif costco := COSTCO_PICTURE.fullmatch( image ):
		address = f"{COSTCO_PICTURES}/adobe/assets/urn:aaid:aem:{costco[ 1 ]}/as/picture.jpg?width={width}&height={width}&fit=contain"
	elif image:
		address = f"{AMAZON_PICTURES}/images/I/{urllib.parse.quote( image , safe='' )}._AC_SL{width}_.jpg"
	else:
		address = f"{AMAZON_PICTURES}/images/P/{urllib.parse.quote( asin.upper() , safe='' )}.01._SL{width}_.jpg"
	request = urllib.request.Request( address , headers={ **HEADERS , "Accept": "image/jpeg,image/png" } )
	deadline = time.monotonic() + TOTAL_SECONDS
	try:
		with _PICTURE_OPENER.open( request , timeout=CONNECT_SECONDS ) as response:
			body = bytearray()
			while chunk := response.read1( 65536 ):
				body += chunk
				if len( body ) > PICTURE_MAX_BYTES:
					raise StoreError( "no_picture" )
				if time.monotonic() > deadline:
					raise StoreError( "store_unreachable" )
	except urllib.error.HTTPError as error:
		error.close()
		raise StoreError( "no_picture" if error.code in ( 400 , 403 , 404 , 410 ) else "store_unreachable" ) from None
	except ( OSError , http.client.HTTPException , ValueError ):
		raise StoreError( "store_unreachable" ) from None
	for start , kind in PICTURE_KINDS:
		if body.startswith( start ):
			return bytes( body ) , kind
	raise StoreError( "no_picture" )
