"""The reorder list: one row for a thing several kits need."""
from __future__ import annotations

import unittest
from typing import Any

from app.kits import stock
from app.models import kits
from app.tests.route_support import RoutesTestCase


def item( name: str , **fields: Any ) -> dict[ str , Any ]:
	return kits.new_item( { "name": name , **fields } )


class SameThingsTest( unittest.TestCase ):
	def test_what_counts_as_the_same( self ) -> None:
		rows = [
			item( "Gauze" ) ,
			item( "Tape, 3M" , asin="B000000001" ) ,
			item( "gauze " , asin="B000000002" ) ,
			item( "Surgical tape" , url="https://www.amazon.com/Tape-3M/dp/b000000001?th=1" ) ,
			item( "Gauze" , asin="B000000003" ) ,
			item( "Splint" , url="https://shop.example/splint" ) ,
			item( "SAM splint" , url="https://shop.example/splint/" ) ,
			item( "Tweezers" ) ,
		]
		found = [ [ rows.index( row ) for row in group ] for group in stock.same_things( rows ) ]
		self.assertEqual( found , [ [ 0 , 2 ] , [ 1 , 3 ] , [ 4 ] , [ 5 , 6 ] , [ 7 ] ] )


class ReorderTest( RoutesTestCase ):
	def make( self , name: str , *items: dict[ str , Any ] ) -> dict[ str , Any ]:
		return kits.create_kit( self.store , self.user.id , { "name": name } , list( items ) )

	def test_one_row_for_several_kits( self ) -> None:
		self.make( "Car" , item( "Gauze" , target_qty=3 , pack_size=10 , price=4 ) , item( "Tape" ) )
		home = self.make( "Home" , item( "Gauze" , target_qty=4 , pack_size=10 ) )
		client = self.sign_in( self.user.id )
		reply = client.get( "/api/reorder" , params={ "sort": "name" } ).json()
		self.assertEqual( ( reply[ "total" ] , [ group[ "name" ] for group in reply[ "groups" ] ] ) , ( 2 , [ "Gauze" , "Tape" ] ) )
		gauze = reply[ "groups" ][ 0 ]
		self.assertEqual( [ ( row[ "kit_name" ] , row[ "needed_qty" ] ) for row in gauze[ "items" ] ] , [ ( "Car" , 3 ) , ( "Home" , 4 ) ] )
		amount = gauze[ "amounts" ][ 0 ]
		# One pack of 10 covers both, not one each.
		self.assertEqual( ( len( gauze[ "amounts" ] ) , amount[ "needed_qty" ] , amount[ "suggested_qty" ] , amount[ "target_qty" ] , amount[ "cost" ] ) , ( 1 , 7 , 10 , 7 , 4 ) )

		kits.set_order( self.store , home[ "id" ] , home[ "items" ][ 0 ][ "id" ] , { "qty": 10 , "ordered_on": "2026-01-01" } )
		buy = client.get( "/api/reorder" , params={ "sort": "name" } ).json()[ "groups" ][ 0 ]
		way = client.get( "/api/reorder" , params={ "show": "on_order" } ).json()[ "groups" ]
		self.assertEqual( [ row[ "kit_name" ] for row in buy[ "items" ] ] , [ "Car" ] )
		self.assertEqual( ( len( way ) , way[ 0 ][ "amounts" ][ 0 ][ "ordered_qty" ] ) , ( 1 , 10 ) )

	def test_units_and_pack_sizes_that_differ( self ) -> None:
		self.make( "Car" , item( "Gloves" , unit="box" , target_qty=2 ) , item( "Wipes" , target_qty=3 , pack_size=10 ) )
		self.make( "Home" , item( "Gloves" , unit="pair" , target_qty=5 ) , item( "Wipes" , target_qty=3 , pack_size=4 ) )
		gloves , wipes = self.sign_in( self.user.id ).get( "/api/reorder" , params={ "sort": "name" } ).json()[ "groups" ]
		self.assertEqual( [ ( each[ "unit" ] , each[ "suggested_qty" ] ) for each in gloves[ "amounts" ] ] , [ ( "box" , 2 ) , ( "pair" , 5 ) ] )
		self.assertEqual( wipes[ "suggested_qty" ] , 14 )


if __name__ == "__main__":
	unittest.main()
