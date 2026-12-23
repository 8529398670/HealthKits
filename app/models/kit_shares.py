"""Who else may open a kit, and the one question every kit route asks first:
may this person do this to that kit (kit_for)."""
from __future__ import annotations

from app.core.db import BUCKET_KIT_SHARES , BUCKET_KITS , BUCKET_USERS , Record , Store
from app.models import to_iso , utc_now
from app.models import kits
from app.models.user_data import register_user_data_not_copied
from app.models.users import User

VIEW = "view"
EDIT = "edit"
OWN = "owner"

_LEVELS = { VIEW: 1 , EDIT: 2 , OWN: 3 }


class KitAccessError( kits.KitError ):
	"""They can see the kit, so saying what they may not do gives nothing
	away."""


class ShareError( kits.KitError ):
	"""Not someone a kit can be shared with."""


def _key( kit_id: str , user_id: int ) -> str:
	return f"{kit_id}:{user_id}"


def access_to( store: Store , kit: Record , user_id: int ) -> str | None:
	"""OWN, EDIT, VIEW, or None for a stranger."""
	if kit[ "user_id" ] == user_id:
		return OWN
	share = store.get( BUCKET_KIT_SHARES , _key( kit[ "id" ] , user_id ) )
	return share[ "access" ] if share is not None else None


def kit_for( store: Store , user_id: int , kit_id: str , need: str = VIEW ) -> tuple[ Record , str ]:
	"""The kit and the person's access to it. KitMissingError for a kit that
	is not there or not theirs to see, which look the same; KitAccessError
	when they may see it but not do this."""
	kit = kits.get_kit( store , kit_id )
	access = access_to( store , kit , user_id ) if kit is not None else None
	if kit is None or access is None:
		raise kits.KitMissingError()
	if _LEVELS[ access ] < _LEVELS[ need ]:
		raise KitAccessError( "kit_owner_only" if need == OWN else "kit_view_only" )
	return kit , access


def kits_for( store: Store , user_id: int ) -> list[ tuple[ Record , str ] ]:
	"""Every kit someone may open, with their access, by name."""
	shared = { share[ "kit_id" ]: share[ "access" ] for _ , share in store.all( BUCKET_KIT_SHARES ) if share[ "user_id" ] == user_id }
	found = [
		( kit , OWN if kit[ "user_id" ] == user_id else shared[ kit[ "id" ] ] )
		for kit in kits.list_kits( store )
		if kit[ "user_id" ] == user_id or kit[ "id" ] in shared
	]
	return sorted( found , key=lambda row: ( row[ 0 ][ "name" ].lower() , row[ 0 ][ "id" ] ) )


def shares_of( store: Store , kit_id: str ) -> list[ Record ]:
	return [ share for _ , share in store.all( BUCKET_KIT_SHARES ) if share[ "kit_id" ] == kit_id ]


def share_kit( store: Store , kit: Record , user_id: int , access: str ) -> None:
	"""Give someone access, or change what they have."""
	with store.transaction() as tx:
		record = tx.get( BUCKET_USERS , user_id )
		target = None if record is None else User.from_record( record )
		if target is None or target.disabled or target.is_service or user_id == kit[ "user_id" ]:
			raise ShareError( "cannot_share_with" )
		if tx.get( BUCKET_KITS , kit[ "id" ] ) is None:
			raise kits.KitMissingError()
		tx.put( BUCKET_KIT_SHARES , _key( kit[ "id" ] , user_id ) , {
			"kit_id": kit[ "id" ] ,
			"user_id": user_id ,
			"access": access ,
			"created_at": to_iso( utc_now() ) ,
		} )


def unshare_kit( store: Store , kit_id: str , user_id: int ) -> bool:
	return store.delete_where( BUCKET_KIT_SHARES , lambda _key , share: share[ "kit_id" ] == kit_id and share[ "user_id" ] == user_id ) > 0


register_user_data_not_copied( "kit_shares" , "shared with other people" )
