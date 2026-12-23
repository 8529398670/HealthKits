"""The starter kits, from config/kit_templates.yaml. Bundled with the code and
read once: a mistake in the file stops the server at startup, not a person
halfway through making a kit."""
from __future__ import annotations

from functools import cache
from typing import Annotated , Any

import msgspec
import yaml
from msgspec import Meta

from app.core.assets import CODE_ROOT

TEMPLATES_FILE = CODE_ROOT / "config" / "kit_templates.yaml"


class TemplateItem( msgspec.Struct , kw_only=True , forbid_unknown_fields=True ):
	name: Annotated[ str , Meta( min_length=1 , max_length=160 ) ]
	qty: Annotated[ float , Meta( gt=0 ) ]
	unit: str = ""
	category: str = ""
	notes: str = ""
	never_expires: bool = False
	shelf_months: Annotated[ int | None , Meta( description="How long one usually keeps. The date printed on it is the one that counts." ) ] = None


class TemplateSource( msgspec.Struct , kw_only=True , forbid_unknown_fields=True ):
	name: str
	url: str


class KitTemplate( msgspec.Struct , kw_only=True , forbid_unknown_fields=True ):
	id: str
	name: str
	group: str
	situation: str
	icon: Annotated[ str , Meta( description="A Bootstrap icon's name." ) ]
	description: str
	sources: Annotated[ list[ TemplateSource ] , Meta( description="The published advice it draws on. Not every item comes from it." ) ]
	items: list[ TemplateItem ]


@cache
def all_templates() -> list[ KitTemplate ]:
	found = msgspec.convert( yaml.safe_load( TEMPLATES_FILE.read_bytes() ) , list[ KitTemplate ] )
	if len( { template.id for template in found } ) != len( found ):
		raise RuntimeError( f"{TEMPLATES_FILE} has two starter kits with one id" )
	return found


def find( template_id: str ) -> KitTemplate | None:
	return next( ( template for template in all_templates() if template.id == template_id ) , None )


def item_fields( item: TemplateItem ) -> dict[ str , Any ]:
	return {
		"name": item.name ,
		"target_qty": float( item.qty ) ,
		"unit": item.unit ,
		"category": item.category ,
		"notes": item.notes ,
		"never_expires": item.never_expires ,
		"shelf_months": item.shelf_months ,
	}
