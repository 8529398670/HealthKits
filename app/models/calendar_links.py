"""The secret address a calendar app reads someone's dates from. A calendar
app cannot sign in, so whoever holds the address can read it: it shows item
and kit names and dates, nothing else, and changes nothing. Each account has
one at most; making another replaces it.

The secret is random, so it is stored as a sha256, like a view link's.
"""
from __future__ import annotations

from app.core import encryption
from app.core.db import BUCKET_CALENDAR_LINKS , BUCKET_USERS , Record , Store , Transaction
from app.models import to_iso , utc_now
from app.models.sessions import join_credential , split_credential
from app.models.user_data import register_user_data_not_copied
from app.models.users import User


def get_link( store: Store , user_id: int ) -> Record | None:
	for _ , link in store.all( BUCKET_CALENDAR_LINKS ):
		if link[ "user_id" ] == user_id:
			return link
	return None


def make_link( store: Store , user_id: int ) -> tuple[ str , Record ]:
	"""A new link in place of any old one: (credential, record). The
	credential is shown once."""
	secret = encryption.url_token( 32 )
	link: Record = {
		"id": encryption.url_token( 12 ) ,
		"user_id": user_id ,
		"secret_hash": encryption.sha256_hex( secret ) ,
		"created_at": to_iso( utc_now() ) ,
	}
	with store.transaction() as tx:
		delete_link_for_user_tx( tx , user_id )
		tx.put( BUCKET_CALENDAR_LINKS , link[ "id" ] , link )
	return join_credential( store , link[ "id" ] , secret ) , link


def revoke_link( store: Store , user_id: int ) -> bool:
	return store.delete_where( BUCKET_CALENDAR_LINKS , lambda _key , link: link[ "user_id" ] == user_id ) > 0


def delete_link_for_user_tx( tx: Transaction , user_id: int ) -> None:
	"""Inside revoke_all_credentials and delete_user: it is a way to read the
	account, so it ends with the others."""
	tx.delete_where( BUCKET_CALENDAR_LINKS , lambda _key , link: link[ "user_id" ] == user_id )


def user_of( store: Store , credential: str ) -> User | None:
	"""Whose dates a link reads. None for anything wrong with it, or an
	account that is gone, disabled or expired: they all look the same."""
	parts = split_credential( store , credential )
	if parts is None:
		return None
	link = store.get( BUCKET_CALENDAR_LINKS , parts[ 0 ] )
	if link is None or not encryption.constant_time_equal( link[ "secret_hash" ] , encryption.sha256_hex( parts[ 1 ] ) ):
		return None
	record = store.get( BUCKET_USERS , link[ "user_id" ] )
	user = None if record is None else User.from_record( record )
	if user is None or user.disabled:
		return None
	return user


register_user_data_not_copied( "calendar_links" , "a secret address belongs to one account" )
