"""Sorting an import into kits, and moving an item to another one."""
from __future__ import annotations

import unittest
from typing import Any
from unittest import mock

from app.kits import sorting , stores , templates
from app.models import kit_shares , kits
from app.tests.route_support import RoutesTestCase


def kit( kit_id: str , name: str , starter: str = "" , situation: str = "" ) -> tuple[ dict[ str , Any ] , list[ dict[ str , Any ] ] ]:
	items = [ kits.new_item( templates.item_fields( item ) ) for item in templates.find( starter ).items ] if starter else []
	return { "id": kit_id , "name": name , "situation": situation } , items


def sort( names: list[ str ] , *into: Any ) -> list[ sorting.Placement ]:
	return sorting.sort_items( [ { "name": name , "category": "" , "asin": "" } for name in names ] , list( into ) )


class SortingTest( unittest.TestCase ):
	def test_topics_file( self ) -> None:
		known = sorting.topics()
		for index in range( len( known.all ) ):
			self.assertNotIn( index , known.wider( index ) )
		self.assertNotIn( sorting.OTHER_NAME , [ topic.name for topic in known.all ] )

	def test_goes_to_the_kit_that_fits( self ) -> None:
		into = [ kit( "aid" , "Home first aid kit" , "first-aid-home" ) , kit( "sugar" , "Diabetes" ) , kit( "car" , "Car" ) ]
		found = sort( [ "Neosporin Antibiotic Ointment, 1 oz" , "OneTouch Verio Test Strips" , "Jumper Cables 20 ft" , "tweezers" ] , *into )
		self.assertEqual( [ place.kit_id for place in found ] , [ "aid" , "sugar" , "car" , "aid" ] )
		self.assertEqual( ( found[ 3 ].reason , found[ 3 ].in_kits ) , ( sorting.SAME_ITEM , [ "aid" ] ) )

	def test_new_kits( self ) -> None:
		floss = [ "Dental Floss" , "Colgate Toothpaste" , "Soft toothbrush" ]
		self.assertEqual( { place.new_kit for place in sort( floss ) } , { "Dental supplies" } )
		# Too little for a kit of its own.
		self.assertEqual( sort( floss[ :1 ] )[ 0 ].new_kit , "Hygiene supplies" )
		unknown = sort( [ "Cast iron skillet" ] , kit( "aid" , "First aid" ) )[ 0 ]
		self.assertEqual( ( unknown.new_kit , unknown.reason , unknown.sure ) , ( sorting.OTHER_NAME , sorting.NO_MATCH , False ) )

	def test_names_without_words( self ) -> None:
		self.assertEqual( [ place.new_kit for place in sort( [ "12" , "包帯" , "The" ] , kit( "x" , "X" , "burns" ) ) ] , [ sorting.OTHER_NAME ] * 3 )


class SortRoutesTest( RoutesTestCase ):
	def make( self , owner: Any , name: str , *names: str ) -> dict[ str , Any ]:
		return kits.create_kit( self.store , owner.id , { "name": name } , [ kits.new_item( { "name": each } ) for each in names ] )

	def test_sorts_only_into_kits_that_may_be_changed( self ) -> None:
		theirs = self.make( self.owner , "Diabetes" , "Insulin" )
		self.assertEqual( self.sort_one( "Insulin" )[ "kit_id" ] , None )
		kit_shares.share_kit( self.store , theirs , self.user.id , "view" )
		self.assertEqual( self.sort_one( "Insulin" )[ "kit_id" ] , None )
		kit_shares.share_kit( self.store , theirs , self.user.id , "edit" )
		found = self.sort_one( "Insulin" )
		self.assertEqual( ( found[ "kit_id" ] , found[ "kit_name" ] , found[ "reason" ] ) , ( theirs[ "id" ] , "Diabetes" , "same_item" ) )

	def sort_one( self , name: str ) -> dict[ str , Any ]:
		status , reply = self.send( self.sign_in( self.user.id ) , "/api/import/sort" , items=[ { "name": name } ] )
		self.assertEqual( status , 200 , reply )
		return reply[ "items" ][ 0 ]

	def test_move( self ) -> None:
		client = self.sign_in( self.user.id )
		one , two , other = self.make( self.user , "One" , "Gauze" ) , self.make( self.user , "Two" ) , self.make( self.owner , "Other" )
		item_id = one[ "items" ][ 0 ][ "id" ]
		path = f"/api/kits/{one[ 'id' ]}/items/{item_id}"
		self.send( client , path + "/restock" , lots=[ { "qty": 2 , "expires_on": "2030-01-01" } ] )
		self.assertEqual( self.send( client , path + "/move" , to_kit_id=other[ "id" ] )[ 0 ] , 404 )
		status , reply = self.send( client , path + "/move" , to_kit_id=two[ "id" ] )
		self.assertEqual( ( status , reply[ "item" ][ "id" ] , reply[ "item" ][ "usable_qty" ] ) , ( 200 , item_id , 2 ) )
		self.assertEqual( kits.get_kit( self.store , one[ "id" ] )[ "items" ] , [] )
		self.assertEqual( len( kits.get_kit( self.store , two[ "id" ] )[ "items" ][ 0 ][ "history" ] ) , 1 )
		self.assertEqual( self.send( client , path + "/move" , to_kit_id=two[ "id" ] )[ 0 ] , 404 )

	def test_copy( self ) -> None:
		client = self.sign_in( self.user.id )
		one , two , other = self.make( self.user , "One" , "Gauze" ) , self.make( self.user , "Two" ) , self.make( self.owner , "Other" )
		item_id = one[ "items" ][ 0 ][ "id" ]
		path = f"/api/kits/{one[ 'id' ]}/items/{item_id}"
		self.send( client , path + "/restock" , lots=[ { "qty": 2 , "expires_on": "2030-01-01" } ] )
		self.assertEqual( self.send( client , path + "/copy" , to_kit_id=other[ "id" ] )[ 0 ] , 404 )
		for with_stock , qty in ( ( False , 0 ) , ( True , 2 ) ):
			status , reply = self.send( client , path + "/copy" , to_kit_id=two[ "id" ] , with_stock=with_stock )
			self.assertEqual( ( status , reply[ "item" ][ "name" ] , reply[ "item" ][ "usable_qty" ] ) , ( 201 , "Gauze" , qty ) )
			self.assertNotEqual( reply[ "item" ][ "id" ] , item_id )
		self.assertEqual( len( kits.get_kit( self.store , one[ "id" ] )[ "items" ] ) , 1 )
		self.assertEqual( [ item[ "history" ] for item in kits.get_kit( self.store , two[ "id" ] )[ "items" ] ] , [ [] , [] ] )

	def test_an_item_from_before_pictures( self ) -> None:
		kit = self.make( self.user , "Old" , "Gauze" )
		kits.change_kit( self.store , kit[ "id" ] , lambda record: record[ "items" ][ 0 ].pop( "image" ) )
		client = self.sign_in( self.user.id )
		for path in ( f"/api/kits/{kit[ 'id' ]}" , "/api/kit-items" , f"/api/kits/{kit[ 'id' ]}/export" ):
			self.assertEqual( client.get( path ).json()[ "items" ][ 0 ][ "image" ] , "" , path )

	def test_picture( self ) -> None:
		client = self.sign_in( self.user.id )
		with mock.patch.object( stores , "fetch_picture" , return_value=( b"\xff\xd8\xff" , "image/jpeg" ) ) as fetch:
			reply = client.get( "/api/item-picture" , params={ "image": "71K8Q+pPgWL" } )
			self.assertEqual( ( reply.status_code , reply.headers[ "content-type" ] ) , ( 200 , "image/jpeg" ) )
			self.assertIn( "max-age" , reply.headers[ "cache-control" ] )
			fetch.assert_called_once_with( "71K8Q+pPgWL" , "" , "small" )
			walmart = "a6677b10-74a6-44b7-8c2b-7d7f8a968ab7.4d0965d638b32a671be86c9e57ae105c.jpeg"
			self.assertEqual( client.get( "/api/item-picture" , params={ "image": walmart , "size": "large" } ).status_code , 200 )
			for image in ( "GUEST_c4f4444f-1981-412c-9b13-8174bdc1d850" , "costco_a82c1041-8217-4600-aca4-18cbae712abd" ):
				self.assertEqual( client.get( "/api/item-picture" , params={ "image": image } ).status_code , 200 , image )
			for bad in ( { "image": "../../etc/passwd" } , { "image": "GUEST_../../x" } , { "asin": "a/b" } , { "asin": "B000000001" , "size": "9999" } ):
				self.assertEqual( client.get( "/api/item-picture" , params=bad ).status_code , 400 , bad )
			self.assertEqual( client.get( "/api/item-picture" ).status_code , 404 )
			self.assertEqual( fetch.call_count , 4 )

	def test_picture_from_the_product_page( self ) -> None:
		client = self.sign_in( self.user.id )
		kit = self.make( self.user , "One" , "Tape" , "Gauze" )
		kits.edit_item( self.store , kit[ "id" ] , kit[ "items" ][ 0 ][ "id" ] , { "asin": "B000000001" } , None )
		page = ( "<img id='x' src='https://m.media-amazon.com/images/I/11AAAAAAAAL.jpg'><img alt=\"5 > 4\" src=\"https://m.media-amazon.com/images/I/41BBBBBBBBL._SX3_.jpg\" "
			"data-old-hires=\"https://m.media-amazon.com/images/I/81C+CCCCCCL._SL1500_.jpg\" id=\"landingImage\" class=\"a\">" )

		def by_id_only( image: str , asin: str , size: str ) -> tuple[ bytes , str ]:
			if not image:
				raise stores.StoreError( "no_picture" )
			return b"\xff\xd8\xff" , "image/jpeg"

		with mock.patch.object( stores , "_FOUND" , stores._Found() ) , mock.patch.object( stores , "fetch_picture" , side_effect=by_id_only ) , mock.patch.object( stores , "fetch" , return_value=( "" , page ) ) as fetch:
			for _ in range( 2 ):
				self.assertEqual( client.get( "/api/item-picture" , params={ "asin": "B000000001" } ).status_code , 200 )
			self.assertEqual( fetch.call_count , 1 )
			self.assertEqual( [ item[ "image" ] for item in kits.get_kit( self.store , kit[ "id" ] )[ "items" ] ] , [ "81C+CCCCCCL" , "" ] )
			fetch.return_value = ( "" , "<p>No picture</p>" )
			for _ in range( 2 ):
				self.assertEqual( client.get( "/api/item-picture" , params={ "asin": "B000000002" } ).status_code , 404 )
			self.assertEqual( fetch.call_count , 2 )
			# After a robot check no other page is asked for.
			fetch.side_effect = stores.StoreError( "store_refused" )
			for asin in ( "B000000003" , "B000000004" ):
				self.assertEqual( client.get( "/api/item-picture" , params={ "asin": asin } ).status_code , 409 )
			self.assertEqual( fetch.call_count , 3 )

	def test_where_pictures_come_from( self ) -> None:
		for image , start in (
			( "71K8Q+pPgWL" , "https://m.media-amazon.com/images/I/71K8Q%2BpPgWL" ) ,
			( "a6677b10-74a6-44b7-8c2b-7d7f8a968ab7.4d0965d638b32a671be86c9e57ae105c.jpeg" , "https://i5.walmartimages.com/asr/a6677b10" ) ,
			( "GUEST_c4f4444f-1981-412c-9b13-8174bdc1d850" , "https://target.scene7.com/is/image/Target/GUEST_c4f4444f-1981-412c-9b13-8174bdc1d850?wid=160&" ) ,
			( "costco_a82c1041-8217-4600-aca4-18cbae712abd" , "https://gdx-assets.costco.com/adobe/assets/urn:aaid:aem:a82c1041-8217-4600-aca4-18cbae712abd/as/" ) ,
		):
			with mock.patch.object( stores._PICTURE_OPENER , "open" , side_effect=OSError ) as opened , self.assertRaises( stores.StoreError ):
				stores.fetch_picture( image , "" , "small" )
			address = opened.call_args.args[ 0 ].full_url
			self.assertTrue( address.startswith( start ) , address )

	def test_only_the_stores( self ) -> None:
		for address in ( "https://www.walmart.com/lists/shared/WL/x" , "https://www.amazon.com/hz/wishlist/ls/X" ):
			self.assertEqual( stores.check_address( address ) , address )
		for address in ( "http://www.walmart.com/" , "https://walmart.com.evil.example/" , "https://user@www.walmart.com/" , "https://127.0.0.1/" ):
			with self.assertRaises( stores.StoreError , msg=address ):
				stores.check_address( address )


if __name__ == "__main__":
	unittest.main()
