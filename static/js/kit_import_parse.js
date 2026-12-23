// Reads a list somebody already has: CSV, Excel, pasted text, a saved Amazon,
// Walmart, Target or Costco page, Amazon's order history, or this app's own export. All of it happens in
// the browser, so a file never leaves it: the server gets only the rows kept.
//
// A row is { name , qty , expires , never , unit , category , price , url ,
// asin , image , notes , target , badDate , more , listId }: one line of the list,
// listId being the store's own number for it and image its id for the picture. Rows with the
// same name become one item with several lots when they are saved (import.js).
const KitImportParse = {
	// A file claiming to unpack to more than this is not a list.
	unpackedMax: 40 * 1024 * 1024,
	rowsMax: 5000,

	fields: [ "name" , "qty" , "target" , "expires" , "unit" , "category" , "price" , "url" , "asin" , "notes" ],

	// What a column's heading may say, tried in order: "Unit Price" is a price,
	// not a unit.
	headings: [
		[ "asin" , /^asin\b/ ],
		[ "price" , /\bprice\b|^cost\b/ ],
		[ "expires" , /expir|\bexp\b|best (by|before)|use by/ ],
		[ "target" , /^(keep|target|par|goal|wanted|needed|desired)\b|to keep/ ],
		[ "qty" , /^(qty|quantity|original quantity|count|amount|have|in stock|stock|on hand|number)\b/ ],
		[ "name" , /^(name|item|item name|product|product name|title|item description)$/ ],
		[ "name" , /^description$/ ],
		[ "category" , /^(category|type|group|section)$/ ],
		[ "unit" , /^(unit|units|unit of measure|uom)$/ ],
		[ "url" , /^(url|link|website|web address|product url)$/ ],
		[ "notes" , /^(notes?|comments?|remarks?)$/ ],
	],

	blank( fields ) {
		return Object.assign( { name: "" , qty: 1 , expires: null , never: false , unit: "" , category: "" , price: null , url: "" , asin: "" , image: "" , notes: "" , target: null , badDate: "" , more: {} , listId: "" } , fields );
	},

	// Answers { rows } or { table , sheet columns still to be matched }, and what
	// its quantities most likely mean. Throws an errors-like key from import.*.
	async file( file ) {
		if ( file.size > this.unpackedMax ) throw new Error( I18n.get( "import.too_large" ) );
		const bytes = new Uint8Array( await file.arrayBuffer() );
		if ( bytes[ 0 ] === 0x50 && bytes[ 1 ] === 0x4b ) return this.zip( bytes );
		if ( bytes[ 0 ] === 0xd0 && bytes[ 1 ] === 0xcf ) throw new Error( I18n.get( "import.old_excel" ) );
		return this.text( this.decode( bytes ) , /\.(csv|tsv)$/i.test( file.name ) );
	},

	decode( bytes ) {
		if ( bytes[ 0 ] === 0xff && bytes[ 1 ] === 0xfe ) return new TextDecoder( "utf-16le" ).decode( bytes );
		if ( bytes[ 0 ] === 0xfe && bytes[ 1 ] === 0xff ) return new TextDecoder( "utf-16be" ).decode( bytes );
		try {
			return new TextDecoder( "utf-8" , { fatal: true } ).decode( bytes );
		} catch ( notUtf8 ) {
			return new TextDecoder( "windows-1252" ).decode( bytes );
		}
	},

	text( text , isTable ) {
		const trimmed = text.replace( /^\ufeff/ , "" ).trim();
		if ( /^\{/.test( trimmed ) ) return this.json( trimmed );
		if ( /^</.test( trimmed ) ) return { rows: this.storePage( trimmed , this.savedFrom( trimmed ) ).rows , meaning: "want" };
		if ( this.closedList( trimmed ) ) throw new Error( I18n.get( "import.save_page" ) );
		const table = this.csv( trimmed );
		const header = this.header( table );
		const wide = table.filter( ( row ) => row.length > 1 ).length;
		const tabbed = trimmed.split( /\r?\n/ ).filter( ( line ) => line.includes( "\t" ) ).length;
		if ( isTable || ( header && Object.keys( header.columns ).length > 1 ) || ( tabbed > 1 && tabbed >= wide / 2 ) ) return this.fromTable( table , false );
		return { rows: this.lines( trimmed ) , meaning: "have" };
	},

	/* This app's own export */

	json( text ) {
		let kit;
		try {
			kit = JSON.parse( text );
		} catch ( error ) {
			throw new Error( I18n.get( "import.unreadable" ) );
		}
		if ( !kit || !kit.health_kit || !Array.isArray( kit.items ) ) throw new Error( I18n.get( "import.unreadable" ) );
		const text_of = ( value ) => typeof value === "string" ? value : "";
		const rows = kit.items.flatMap( ( item ) => {
			const lots = Array.isArray( item.lots ) && item.lots.length > 0 ? item.lots : [ { qty: 0 , expires_on: null } ];
			return lots.map( ( lot ) => this.blank( {
				name: text_of( item.name ) , qty: Number( lot.qty ) || 0 , expires: this.date( text_of( lot.expires_on ) , "mdy" ) , never: item.never_expires === true,
				unit: text_of( item.unit ) , category: text_of( item.category ) , notes: text_of( item.notes ) , url: text_of( item.url ) , asin: text_of( item.asin ) , image: this.imageShape.test( text_of( item.image ) ) ? item.image : "",
				price: typeof item.price === "number" ? item.price : null , target: Number( item.target_qty ) || 0,
				more: Object.fromEntries( [ "reorder_at" , "pack_size" , "lead_days" , "manual_rate" , "shelf_months" ].filter( ( name ) => item[ name ] !== undefined ).map( ( name ) => [ name , item[ name ] ] ) ),
			} ) );
		} );
		return { rows: rows , meaning: "have" , exact: true , name: text_of( kit.name ) };
	},

	/* CSV and Excel */

	// Quotes, doubled quotes and line breaks inside quotes, with whichever of
	// comma, semicolon and tab the first line has most of.
	csv( text ) {
		const first = text.split( /\r?\n/ , 1 )[ 0 ];
		const comma = [ "," , ";" , "\t" ].map( ( mark ) => [ mark , first.split( mark ).length ] ).sort( ( a , b ) => b[ 1 ] - a[ 1 ] )[ 0 ][ 0 ];
		const rows = [];
		let row = [];
		let cell = "";
		let quoted = false;
		for ( let index = 0 ; index < text.length ; index += 1 ) {
			const char = text[ index ];
			if ( quoted ) {
				if ( char !== "\"" ) cell += char;
				else if ( text[ index + 1 ] === "\"" ) {
					cell += "\"";
					index += 1;
				} else quoted = false;
			} else if ( char === "\"" && cell === "" ) quoted = true;
			else if ( char === comma ) {
				row.push( cell );
				cell = "";
			} else if ( char === "\n" ) {
				row.push( cell.replace( /\r$/ , "" ) );
				rows.push( row );
				if ( rows.length > this.rowsMax ) return rows;
				row = [];
				cell = "";
			} else cell += char;
		}
		row.push( cell );
		rows.push( row );
		return rows.filter( ( each ) => each.some( ( value ) => value.trim() !== "" ) );
	},

	columnsOf( row ) {
		const columns = {};
		this.headings.forEach( ( [ field , pattern ] ) => row.forEach( ( value , index ) => {
			const text = String( value ).trim().toLowerCase().replace( /[_\s]+/g , " " );
			if ( columns[ field ] === undefined && !Object.values( columns ).includes( index ) && pattern.test( text ) ) columns[ field ] = index;
		} ) );
		return columns;
	},

	// The heading row, which may sit under a title or two.
	header( table ) {
		for ( let index = 0 ; index < Math.min( table.length , 10 ) ; index += 1 ) {
			const columns = this.columnsOf( table[ index ] );
			if ( columns.name !== undefined ) return { index: index , columns: columns };
		}
		return null;
	},

	fromTable( table , epoch1904 ) {
		if ( table.length === 0 ) return { rows: [] , meaning: "have" };
		const header = this.header( table );
		const width = Math.max( ...table.map( ( row ) => row.length ) );
		const titles = Array.from( { length: width } , ( _ , index ) =>
			( header && String( table[ header.index ][ index ] || "" ).trim() ) || KitUI.say( "import.column" , { number: index + 1 } ) );
		let body = header ? table.slice( header.index + 1 ) : table;
		// Amazon's order history lists what was cancelled as well.
		const status = titles.findIndex( ( title ) => /^order status$/i.test( title ) );
		if ( status >= 0 ) body = body.filter( ( row ) => !/cancel/i.test( row[ status ] || "" ) );
		// With no headings, the name is the first column that is mostly words.
		const words = Array.from( { length: width } , ( _ , index ) => body.filter( ( row ) => /\p{L}{2}/u.test( row[ index ] || "" ) ).length );
		const columns = header ? header.columns : { name: Math.max( 0 , words.findIndex( ( count ) => count >= body.length / 2 ) ) };
		return { table: { titles: titles , body: body , epoch1904: Boolean( epoch1904 ) } , columns: columns , meaning: "have" };
	},

	// The table's rows under a choice of columns. order says how 3/12 is read.
	tableRows( table , columns , order ) {
		return table.body.map( ( cells ) => {
			const cell = ( field ) => columns[ field ] === undefined ? "" : String( cells[ columns[ field ] ] ?? "" ).trim().replace( /^'(?=[=+\-@])/ , "" );
			const when = cell( "expires" );
			const never = /^never$/i.test( when );
			const wanted = !never && when !== "" && !/^(none|n\/?a|-|unknown)$/i.test( when );
			const expires = wanted ? this.date( when , order , table.epoch1904 ) : null;
			const price = this.price( cell( "price" ) );
			return this.blank( {
				name: cell( "name" ) , qty: this.quantity( cell( "qty" ) , 1 ) , target: this.quantity( cell( "target" ) , null ),
				expires: expires , never: never , badDate: wanted && expires === null ? when : "",
				unit: cell( "unit" ) , category: cell( "category" ) , price: price , url: this.webAddress( cell( "url" ) ) , asin: this.asin( cell( "asin" ) ) , notes: cell( "notes" ),
			} );
		} ).filter( ( row ) => row.name !== "" );
	},

	// Whether any date could be read two ways.
	dateOrder( table , columns ) {
		if ( columns.expires === undefined ) return { asks: false , order: "mdy" };
		const found = table.body.map( ( cells ) => /^(\d{1,2})[/.-](\d{1,2})[/.-]\d{2,4}$/.exec( String( cells[ columns.expires ] ?? "" ).trim() ) ).filter( Boolean );
		if ( found.some( ( parts ) => Number( parts[ 1 ] ) > 12 ) ) return { asks: false , order: "dmy" };
		if ( found.some( ( parts ) => Number( parts[ 2 ] ) > 12 ) ) return { asks: false , order: "mdy" };
		return { asks: found.length > 0 , order: /^en-(US|PH)\b|^en$/i.test( navigator.language || "en" ) ? "mdy" : "dmy" };
	},

	quantity( text , missing ) {
		const found = /\d+(?:[.,]\d+)?/.exec( text.replace( /(\d)[, ](?=\d{3}\b)/g , "$1" ) );
		if ( !found ) return missing;
		return Math.min( Number( found[ 0 ].replace( "," , "." ) ) , 100000 );
	},

	// "$1,234.50" and "1.234,50 EUR": the last mark with two digits after it is
	// the decimal one.
	price( text ) {
		const digits = String( text ).replace( /[^\d.,]/g , "" );
		if ( !/\d/.test( digits ) ) return null;
		const cents = /[.,](\d{1,2})$/.exec( digits );
		const whole = ( cents ? digits.slice( 0 , cents.index ) : digits ).replace( /\D/g , "" );
		const value = Number( ( whole || "0" ) + "." + ( cents ? cents[ 1 ] : "0" ) );
		return value <= 1000000 ? value : null;
	},

	webAddress( text ) {
		return /^https?:\/\/\S+$/i.test( text ) && text.length <= 2000 ? text : "";
	},

	asin( text ) {
		return /^[A-Z0-9]{10}$/i.test( text ) ? text.toUpperCase() : "";
	},

	/* Dates */

	months: [ "jan" , "feb" , "mar" , "apr" , "may" , "jun" , "jul" , "aug" , "sep" , "oct" , "nov" , "dec" ],

	// A day as 2027-05-31, or null for anything not surely a date. A month alone
	// means good through its last day, which is how packages mean it.
	date( value , order , epoch1904 ) {
		const text = String( value ).trim().replace( /[T ]\d{1,2}:\d{2}.*$/ , "" );
		let found;
		if ( ( found = /^(\d{4})[-/.](\d{1,2})[-/.](\d{1,2})$/.exec( text ) ) ) return this.made( found[ 1 ] , found[ 2 ] , found[ 3 ] );
		if ( ( found = /^(\d{4})[-/.](\d{1,2})$/.exec( text ) ) ) return this.made( found[ 1 ] , found[ 2 ] , 0 );
		if ( ( found = /^(\d{1,2})[/.-](\d{1,2})[/.-](\d{4}|\d{2})$/.exec( text ) ) ) {
			return order === "dmy" ? this.made( found[ 3 ] , found[ 2 ] , found[ 1 ] ) : this.made( found[ 3 ] , found[ 1 ] , found[ 2 ] );
		}
		if ( ( found = /^(\d{1,2})[/.-](\d{4}|\d{2})$/.exec( text ) ) ) return this.made( found[ 2 ] , found[ 1 ] , 0 );
		const named = /\b(jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)[a-z]*\b/i.exec( text );
		if ( named ) {
			const month = this.months.indexOf( named[ 1 ].toLowerCase() ) + 1;
			const rest = ( text.slice( 0 , named.index ) + " " + text.slice( named.index + named[ 0 ].length ) ).match( /\d+/g ) || [];
			const year = rest.find( ( part ) => part.length === 4 ) || ( rest.length > 0 && rest[ rest.length - 1 ].length === 2 ? rest[ rest.length - 1 ] : null );
			if ( !year || rest.length > 2 ) return null;
			const day = rest.length === 2 ? rest[ rest.indexOf( year ) === 0 ? 1 : 0 ] : 0;
			return this.made( year , month , day );
		}
		// How Excel stores a day: a count from 1899-12-30, or from 1904.
		if ( /^\d{5}(\.\d+)?$/.test( text ) ) {
			const day = new Date( Date.UTC( epoch1904 ? 1904 : 1899 , epoch1904 ? 0 : 11 , epoch1904 ? 1 : 30 ) + Math.floor( Number( text ) ) * 86400000 );
			return this.made( day.getUTCFullYear() , day.getUTCMonth() + 1 , day.getUTCDate() );
		}
		return null;
	},

	// day 0: the month's last.
	made( year , month , day ) {
		const full = Number( year ) < 100 ? 2000 + Number( year ) : Number( year );
		const last = new Date( Date.UTC( full , Number( month ) , 0 ) ).getUTCDate();
		const chosen = Number( day ) === 0 ? last : Number( day );
		if ( full < 1990 || full > 2200 || month < 1 || month > 12 || chosen > last ) return null;
		return [ full , month , chosen ].map( ( part ) => String( Number( part ) ).padStart( 2 , "0" ) ).join( "-" );
	},

	/* Pasted text */

	// What copying from a shop's page brings along besides the products.
	junk: /^(add to (cart|basket|list)|see (all )?(buying )?options?|move|remove|delete|share|edit|prime|free (delivery|returns)|in stock\.?|only \d+ left.*|price:?|quantity:?|qty:?|comments?.*|item added.*|by .{1,40} \(author\)|\d(\.\d)? out of 5 stars.*|[$£€]?\s?[\d.,]+(\s?(usd|eur|gbp))?|buy (it )?again|view your item|need: \d+|item price is .*|now [$£€][\d.,]+|deal|(actual color|clothing size): .*)$/i,

	lines( text ) {
		return text.split( /\r?\n/ ).map( ( line ) => this.line( line ) ).filter( Boolean ).slice( 0 , this.rowsMax );
	},

	line( raw ) {
		let text = raw.trim().replace( /^(?:[-*+•▪◦]\s+)?(?:\[[ xX]?\]\s*)?/ , "" ).replace( /^[☐☑✓✔]\s*/ , "" ).trim();
		if ( text === "" || this.junk.test( text ) ) return null;
		const row = this.blank( {} );

		const link = /https?:\/\/\S+/i.exec( text );
		if ( link ) {
			row.url = this.webAddress( link[ 0 ].replace( /[),.;]+$/ , "" ) );
			const product = this.product( row.url );
			if ( product ) {
				row.asin = product.asin;
				row.url = product.url;
			}
			text = text.replace( link[ 0 ] , " " ).trim();
			if ( text.replace( /[^\p{L}]/gu , "" ) === "" && product ) text = product.name || product.number;
		}

		const date = /[\s,;(–-]*\b(?:exp(?:ir(?:es|y|ation))?(?:\s+date)?|use by|best (?:by|before))\b[.:]?\s*(?:on\s+)?([^)]+?)\)?\s*$/i.exec( text );
		if ( date ) {
			row.expires = this.date( date[ 1 ] , /^en-(US|PH)\b|^en$/i.test( navigator.language || "en" ) ? "mdy" : "dmy" );
			if ( row.expires === null ) row.badDate = date[ 1 ].trim();
			text = text.slice( 0 , date.index ).trim();
		}

		text = text.replace( /^\d+[.)]\s+/ , "" );
		const amounts = [
			/^(\d+(?:\.\d+)?)\s*[x×]\s+(?=\S)/i,
			// "2 gauze pads", but not "3 inch gauze" or "4 oz bottle".
			/^(\d+(?:\.\d+)?)\s+(?!(?:in|inch|inches|mm|cm|m|ft|foot|feet|ml|l|mg|g|kg|oz|fl|lb|lbs|ply|pc|pcs|pack|ct|count|hour|hr|day|way|x)\b)(?=\p{L})/iu,
			/\s+[x×]\s*(\d+(?:\.\d+)?)$/i,
			/\s*\((\d+)\)$/,
			/[\s,:;-]+(?:qty|quantity)[.:]?\s*(\d+(?:\.\d+)?)$/i,
			/\s*:\s*(\d+(?:\.\d+)?)$/,
		];
		for ( const pattern of amounts ) {
			const found = pattern.exec( text );
			if ( !found ) continue;
			row.qty = Math.min( Number( found[ 1 ] ) , 100000 );
			text = text.replace( pattern , "" );
			break;
		}
		row.name = text.replace( /[\s,;:–-]+$/ , "" ).trim();
		return row.name === "" ? null : row;
	},

	/* The stores */

	// A picture's id as IMAGE_PATTERN in app/routes/kit_shapes.py has it.
	imageShape: /^([A-Za-z0-9][A-Za-z0-9+-]{7,19}|[0-9a-f-]{36}\.[0-9a-f]{32}\.(jpeg|jpg|png|webp)|(GUEST|costco)_[0-9a-f-]{36})$/,

	walmartHost( host ) {
		return /^(www\.)?walmart\.com$/i.test( host );
	},

	amazonHost( host ) {
		return /(^|\.)amazon\.(com|ca|co\.uk|de|fr|it|es|nl|se|pl|ie|in|sg|ae|sa|eg|co\.jp|com\.au|com\.br|com\.mx|com\.tr|com\.be)$/i.test( host );
	},

	targetHost( host ) {
		return /^(www\.)?target\.com$/i.test( host );
	},

	costcoHost( host ) {
		return /^(www\.)?(costco\.(com|ca)|costcobusinessdelivery\.com)$/i.test( host );
	},

	// Which store a saved page is from: the address the browser wrote at its top,
	// or else the store whose pictures it shows.
	savedFrom( html ) {
		const noted = /<!-- saved from url=\(\d+\)(https?:\/\/[^\s>]+)/.exec( html.slice( 0 , 5000 ) );
		try {
			const host = noted ? new URL( noted[ 1 ] ).hostname : "";
			if ( [ this.walmartHost( host ) , this.amazonHost( host ) , this.targetHost( host ) , this.costcoHost( host ) ].includes( true ) ) return noted[ 1 ];
		} catch ( error ) { /* no address there: go by the pictures */ }
		if ( /walmartimages\.com/.test( html ) ) return "https://www.walmart.com/";
		if ( /target\.scene7\.com/.test( html ) ) return "https://www.target.com/";
		if ( /gdx-assets\.costco\.com|costco-static\.com/.test( html ) ) return "https://www.costco.com/";
		return "https://www.amazon.com/";
	},

	// Whether what was pasted is only the address of a Target or Costco page that
	// is no product. Neither shows a list to someone who is not signed in.
	closedList( text ) {
		if ( /\s/.test( text ) || !/^https?:\/\//i.test( text ) || this.product( text ) ) return false;
		try {
			const host = new URL( text ).hostname;
			return this.targetHost( host ) || this.costcoHost( host );
		} catch ( error ) {
			return false;
		}
	},

	// The address, when what was pasted is one store list and nothing else.
	// Walmart shows a list to others at its shared address only, and the address
	// bar gives its owner the other one.
	listAddress( text ) {
		const only = text.trim();
		if ( /\s/.test( only ) || !/^https?:\/\//i.test( only ) ) return "";
		try {
			const url = new URL( only );
			if ( this.walmartHost( url.hostname ) ) {
				const list = /^\/lists\/(?:shared\/)?([A-Z]{2})\/([0-9a-f-]{36})(?:\/|$)/i.exec( url.pathname );
				return list ? "https://www.walmart.com/lists/shared/" + list[ 1 ].toUpperCase() + "/" + list[ 2 ].toLowerCase() : "";
			}
			return ( this.amazonHost( url.hostname ) && !this.product( only ) ) || /^(www\.)?(amzn\.\w+|a\.co)$/i.test( url.hostname ) ? only.replace( /^http:/i , "https:" ) : "";
		} catch ( error ) {
			return "";
		}
	},

	// A product's number, short address and the name its address spells. asin is
	// Amazon's number, and empty for anything else.
	product( address ) {
		let url;
		try {
			url = new URL( address );
		} catch ( error ) {
			return null;
		}
		if ( this.walmartHost( url.hostname ) ) {
			const item = /^\/ip\/(?:([^/]+)\/)?(\d{4,20})\/?$/.exec( url.pathname );
			return item ? { asin: "" , number: item[ 2 ] , url: "https://www.walmart.com/ip/" + item[ 2 ] , name: item[ 1 ] === "seot" ? "" : this.spelled( item[ 1 ] ) } : null;
		}
		if ( this.targetHost( url.hostname ) ) {
			const item = /^\/p\/(?:([^/]+)\/)?-\/A-(\d{5,12})\/?$/.exec( url.pathname );
			if ( !item ) return null;
			// One size or color of a product has its own number, after the "?".
			const chosen = /^\d{5,12}$/.test( url.searchParams.get( "preselect" ) || "" ) ? url.searchParams.get( "preselect" ) : "";
			return { asin: "" , number: chosen || item[ 2 ] , url: "https://www.target.com" + url.pathname + ( chosen ? "?preselect=" + chosen : "" ) , name: this.spelled( item[ 1 ] ) };
		}
		if ( this.costcoHost( url.hostname ) ) {
			const item = /^\/p\/-\/([^/]+)\/(\d{4,14})\/?$/.exec( url.pathname ) || /^\/(?:[^/]+\/)*([^/]+)\.product\.(\d{4,14})\.html$/.exec( url.pathname );
			return item ? { asin: "" , number: item[ 2 ] , url: "https://" + url.hostname + url.pathname , name: this.spelled( item[ 1 ] ) } : null;
		}
		const found = /^(?:\/([^/]+))?\/(?:dp|gp\/product|gp\/aw\/d)\/([A-Z0-9]{10})(?:[/?]|$)/i.exec( url.pathname );
		if ( !found || !this.amazonHost( url.hostname ) ) return null;
		const number = found[ 2 ].toUpperCase();
		return { asin: number , number: number , url: "https://" + url.hostname + "/dp/" + number , name: found[ 1 ] === "gp" ? "" : this.spelled( found[ 1 ] ) };
	},

	spelled( part ) {
		try {
			return decodeURIComponent( part || "" ).replace( /-+/g , " " ).trim();
		} catch ( error ) {
			return "";
		}
	},

	// The store's id for the picture an address shows, or "". A page saved with
	// its files points at a copy, which keeps the picture's name; there an Amazon
	// name has to end the way those ids do, since anything may be in that folder.
	imageId( address ) {
		let path;
		try {
			path = decodeURIComponent( String( address ).split( /[?#]/ , 1 )[ 0 ] );
		} catch ( error ) {
			return "";
		}
		const target = /(?:^|\/)(GUEST_[0-9a-f]{8}(?:-[0-9a-f]{4}){3}-[0-9a-f]{12})(?![0-9a-f-])/.exec( path );
		if ( target ) return target[ 1 ];
		const costco = /\/urn:aaid:aem:([0-9a-f]{8}(?:-[0-9a-f]{4}){3}-[0-9a-f]{12})\//.exec( path );
		if ( costco ) return "costco_" + costco[ 1 ];
		const walmart = /(?:^|[/_])([0-9a-f]{8}(?:-[0-9a-f]{4}){3}-[0-9a-f]{12}\.[0-9a-f]{32})(?:\(\d+\))?\.(jpeg|jpg|png|webp)$/.exec( path );
		if ( walmart ) return walmart[ 1 ] + "." + walmart[ 2 ];
		const found = /(^|\/)([A-Z0-9][A-Za-z0-9+-]{9,11})(?:\._[^/]*_)?(?:\(\d+\))?\.(?:jpe?g|png|webp)$/.exec( path );
		if ( !found ) return "";
		return /\/images\/I\/[^/]+$/.test( path ) || /[LS]$/.test( found[ 2 ] ) ? found[ 2 ] : "";
	},

	// The first picture of a product inside node.
	picture( node ) {
		for ( const image of node ? node.querySelectorAll( "img" ) : [] ) {
			for ( const name of [ "data-old-hires" , "data-a-hires" , "data-src" , "src" , "srcset" ] ) {
				const id = this.imageId( image.getAttribute( name ) || "" );
				if ( id ) return id;
			}
		}
		return "";
	},

	storePage( html , address , listOnly=false ) {
		const host = new URL( address ).hostname;
		if ( this.targetHost( host ) || this.costcoHost( host ) ) return this.cardPage( html , address );
		return this.walmartHost( host ) ? this.walmartPage( html , address ) : this.amazonPage( html , address , listOnly );
	},

	// What a store calls the products it suggests, which are not on the list.
	suggested: /^(sponsored|recommended|recommendations|related|similar|trending|featured|recently viewed|popular|you (may|might)|more to consider|more like|frequently bought|customers? also|members? also|guests? also|people also|inspired by|deals? for you|top picks|picked for you|just for you|complete your|don.t forget|consider these|discover more|keep shopping|add more)\b/i,

	// Words a link to a product can carry that are not its name.
	notName: /^(write a review|review (this )?(item|product)|(view|see|shop|show) .{0,30}|details|return.*|track.*|replace.*|sponsored)$/i,

	// A saved Target or Costco page: a list, the cart or orders. It goes by the
	// links to products and not by how the page is put together. A product's card
	// is the largest part of the page that links to no other product.
	cardPage( html , address ) {
		const page = new DOMParser().parseFromString( html , "text/html" );
		page.querySelectorAll( "script, style, noscript, template, header, footer, nav" ).forEach( ( node ) => node.remove() );
		// With a space between pieces, which the page only draws apart. A list to
		// pick a quantity from says every one there is, so its words are left out.
		const words = ( node ) => {
			const walker = page.createTreeWalker( node , NodeFilter.SHOW_TEXT );
			const parts = [];
			while ( walker.nextNode() ) if ( !walker.currentNode.parentElement.closest( "select" ) ) parts.push( walker.currentNode.data );
			return parts.join( " " ).replace( /\s+/g , " " ).trim();
		};
		let links = [];
		page.querySelectorAll( "a[href]" ).forEach( ( node ) => {
			try {
				const product = this.product( new URL( node.getAttribute( "href" ) , address ).href );
				if ( product ) links.push( { node: node , product: product } );
			} catch ( error ) { /* no address: no product */ }
		} );
		links = this.withoutSuggested( page , links , words );

		const products = new Map();
		links.forEach( ( link ) => {
			if ( !products.has( link.product.number ) ) products.set( link.product.number , { product: link.product , nodes: [] } );
			products.get( link.product.number ).nodes.push( link.node );
		} );
		const numbers = new Map( links.map( ( link ) => [ link.node , link.product.number ] ) );
		const rows = [];
		products.forEach( ( { product , nodes } ) => {
			let card = nodes[ 0 ];
			while ( card.parentElement && card.parentElement !== page.body && card.parentElement.localName !== "main"
				&& Array.from( card.parentElement.querySelectorAll( "a[href]" ) ).every( ( node ) => !numbers.has( node ) || numbers.get( node ) === product.number ) ) card = card.parentElement;
			const said = words( card );
			if ( nodes.some( ( node ) => /\bsponsored$/i.test( node.getAttribute( "aria-label" ) || "" ) ) ) return;
			const name = this.cardName( nodes , words ) || product.name;
			if ( !name ) return;
			rows.push( this.blank( {
				name: name , url: product.url , listId: product.number ,
				qty: this.cardQuantity( card , said ) , price: this.cardPrice( said ) ,
				image: nodes.map( ( node ) => this.picture( node ) ).find( Boolean ) || this.picture( card ) ,
			} ) );
		} );
		return { rows: rows.slice( 0 , this.rowsMax ) , next: "" , total: 0 };
	},

	// The links without those under a heading for suggestions: from that heading
	// to the end of the part of the page it heads. All of them when nothing else
	// would be left.
	withoutSuggested( page , links , words ) {
		const dropped = new Set();
		page.querySelectorAll( "h1, h2, h3, h4, [role=heading]" ).forEach( ( heading ) => {
			if ( heading.closest( "a" ) || !this.suggested.test( words( heading ) ) ) return;
			const after = ( link ) => Boolean( heading.compareDocumentPosition( link.node ) & Node.DOCUMENT_POSITION_FOLLOWING );
			let part = heading.parentElement;
			while ( part && !links.some( ( link ) => part.contains( link.node ) ) ) part = part.parentElement;
			if ( part ) links.filter( ( link ) => part.contains( link.node ) && after( link ) ).forEach( ( link ) => dropped.add( link ) );
		} );
		const left = links.filter( ( link ) => !dropped.has( link ) );
		return left.length > 0 ? left : links;
	},

	// A heading in a link, its words, its label, or what its picture is of. A link
	// around a whole card has the price in its words, so those are no name.
	cardName( nodes , words ) {
		const usable = ( name ) => name.length >= 4 && name.length <= 300 && !/[$]\s?\d/.test( name ) && !this.junk.test( name ) && !this.notName.test( name );
		const pick = ( names ) => names.filter( usable ).sort( ( a , b ) => b.length - a.length )[ 0 ] || "";
		return pick( nodes.flatMap( ( node ) => Array.from( node.querySelectorAll( "h2, h3, h4" ) , words ) ) )
			|| pick( nodes.map( words ) )
			|| pick( nodes.map( ( node ) => ( node.getAttribute( "aria-label" ) || "" ).trim() ) )
			|| pick( nodes.flatMap( ( node ) => Array.from( node.querySelectorAll( "img[alt]" ) , ( image ) => image.getAttribute( "alt" ).trim() ) ) );
	},

	cardQuantity( card , said ) {
		const about = /qty|quantity/i;
		for ( const field of card.querySelectorAll( "input, select" ) ) {
			if ( ![ "id" , "name" , "aria-label" , "data-test" , "data-testid" ].some( ( name ) => about.test( field.getAttribute( name ) || "" ) ) ) continue;
			const chosen = field.localName === "select" ? field.querySelector( "option[selected]" ) : field;
			const value = chosen ? Number( chosen.getAttribute( "value" ) || chosen.textContent ) : 0;
			if ( value > 0 && value <= 100000 ) return value;
		}
		const found = /\b(?:qty|quantity)(?: ordered)?\s*:?\s*(\d{1,5})\b/i.exec( said );
		return found ? Number( found[ 1 ] ) || 1 : 1;
	},

	// The price of one if the card says which that is, or the first that is no
	// earlier price and no saving.
	cardPrice( said ) {
		const each = /[$]\s?([\d,]+\.\d{2})\s*(?:\/\s*)?(?:each|ea)\b/i.exec( said );
		if ( each ) return this.price( each[ 1 ] );
		for ( const found of said.matchAll( /[$]\s?([\d,]+\.\d{2})/g ) ) {
			if ( !/(save|saved|reg\.?|was|orig\.?|less|minus|[-\u2212])\s*:?\s*$/i.test( said.slice( 0 , found.index ) ) ) return this.price( found[ 1 ] );
		}
		return null;
	},

	// A Walmart list: the entries its page carries as data, at most the first 20,
	// then those drawn after them, which a page saved after scrolling has. total
	// is how many the list says it has.
	walmartPage( html , address ) {
		const page = new DOMParser().parseFromString( html , "text/html" );
		const rows = [];
		const seen = new Set();
		const add = ( number , fields ) => {
			if ( !fields.name || ( number && seen.has( number ) ) ) return;
			seen.add( number );
			rows.push( this.blank( { ...fields , url: number ? "https://www.walmart.com/ip/" + number : "" } ) );
		};
		let details = null;
		try {
			details = JSON.parse( page.getElementById( "__NEXT_DATA__" ).textContent ).props.pageProps.initialData.data.shoppingListDetails;
		} catch ( error ) { /* another page, or one put together differently */ }
		const entries = details && details.items && Array.isArray( details.items.listItems ) ? details.items.listItems : [];
		entries.forEach( ( entry ) => {
			const product = entry.product || {};
			const price = product.priceInfo && product.priceInfo.currentPrice ? Number( product.priceInfo.currentPrice.price ) : 0;
			const qty = Number( entry.requestedQuantity );
			add( /^\d+$/.test( product.usItemId || "" ) ? product.usItemId : "" , {
				name: String( product.name || entry.genericItemName || "" ).trim(),
				qty: qty > 0 ? Math.min( qty , 100000 ) : 1,
				price: price > 0 ? price : null,
				image: this.imageId( product.imageInfo ? product.imageInfo.thumbnailUrl || "" : "" ),
				listId: String( entry.listItemId || "" ),
			} );
		} );
		const text = ( node ) => node ? node.textContent.replace( /\s+/g , " " ).trim() : "";
		page.querySelectorAll( "li.list-tile" ).forEach( ( tile ) => {
			const link = Array.from( tile.querySelectorAll( "a[href*='/ip/']" ) ).find( ( each ) => text( each ) !== "" );
			let product = null;
			try {
				product = link ? this.product( new URL( link.getAttribute( "href" ) , address ).href ) : null;
			} catch ( error ) { /* no address: no product */ }
			if ( !product ) return;
			const need = /\bNeed: ?(\d+)/.exec( text( tile ) );
			const price = /Item price is (?:Now )?([$\d.,]*\d)/i.exec( text( tile ) );
			add( product.number , { name: text( link ) , qty: need ? Number( need[ 1 ] ) || 1 : 1 , price: price ? this.price( price[ 1 ] ) : null , image: this.picture( tile ) , listId: product.number } );
		} );
		const total = details && details.list ? Number( details.list.lineItemCount ) || 0 : 0;
		return { rows: rows , next: "" , total: total };
	},

	// The products on a list, cart or orders page, and where its next page is.
	// DOMParser runs no script and loads nothing. With listOnly, only a list's
	// own entries count: the page Amazon shows for a list that is not there
	// can carry an advert.
	amazonPage( html , address , listOnly=false ) {
		const page = new DOMParser().parseFromString( html , "text/html" );
		const saved = page.querySelector( "link[rel=canonical]" );
		const at = ( href ) => {
			try {
				return new URL( href , address ).href;
			} catch ( error ) {
				return "";
			}
		};
		const base = saved && this.product( at( saved.getAttribute( "href" ) ) ) ? null : address;
		const text = ( node ) => node ? node.textContent.replace( /\s+/g , " " ).trim() : "";
		const rows = [];
		const add = ( link , fields ) => {
			const product = link ? this.product( at( link.getAttribute( "href" ) || "" ) ) : null;
			const name = ( link && link.getAttribute( "title" ) ) || text( link );
			if ( name === "" ) return;
			rows.push( this.blank( { name: name , asin: product ? product.asin : "" , url: product ? product.url : "" , ...fields } ) );
		};

		// A wish list, or a shopping list.
		page.querySelectorAll( "li[data-itemid]" ).forEach( ( item ) => {
			const wanted = this.quantity( text( item.querySelector( "[id^=itemRequested_]" ) ) , 1 );
			const price = Number( item.getAttribute( "data-price" ) );
			add( item.querySelector( "a[id^=itemName_]" ) || item.querySelector( "a[href*='/dp/'][title]" ) , {
				listId: item.getAttribute( "data-itemid" ),
				qty: wanted || 1,
				price: Number.isFinite( price ) && price > 0 ? price : this.price( text( item.querySelector( ".a-price .a-offscreen" ) ) ),
				notes: text( item.querySelector( "[id^=itemComment_]" ) ),
				image: this.picture( item.querySelector( "[id^=itemImage_]" ) ) || this.picture( item ),
			} );
		} );
		if ( listOnly ) return { rows: rows , next: this.nextPage( page , at ) };
		// The cart.
		if ( rows.length === 0 ) page.querySelectorAll( "[data-asin][data-quantity]" ).forEach( ( item ) => {
			const link = item.querySelector( "a.sc-product-link[href*='/']" ) || item.querySelector( "a[href*='/dp/'], a[href*='/gp/product/']" );
			const title = text( item.querySelector( ".sc-product-title .a-truncate-full, .sc-product-title" ) );
			add( link , { ...( title ? { name: title } : {} ) , qty: this.quantity( item.getAttribute( "data-quantity" ) , 1 ) || 1 , price: this.price( item.getAttribute( "data-price" ) || "" ) , image: this.picture( item ) } );
		} );
		// Orders, or any page naming products: each once, by its longest link text.
		if ( rows.length === 0 && base ) {
			const best = new Map();
			const pictures = new Map();
			page.querySelectorAll( "a[href*='/dp/'], a[href*='/gp/product/']" ).forEach( ( link ) => {
				const product = this.product( at( link.getAttribute( "href" ) ) );
				const name = text( link );
				if ( product && !pictures.get( product.asin ) ) pictures.set( product.asin , this.picture( link ) );
				if ( !product || name.length < 4 || this.junk.test( name ) ) return;
				if ( !best.has( product.asin ) || text( best.get( product.asin ) ).length < name.length ) best.set( product.asin , link );
			} );
			best.forEach( ( link , asin ) => add( link , { image: pictures.get( asin ) } ) );
		}
		return { rows: rows , next: this.nextPage( page , at ) };
	},

	// Amazon's list page loads the rest as it is scrolled, from an address it
	// carries in the page. After the last page that address has an empty token,
	// which would start the list over.
	nextPage( page , at ) {
		const address = this.moreAddress( page , at );
		return /[?&](paginationToken|lek)=(&|$)/.test( address ) ? "" : address;
	},

	moreAddress( page , at ) {
		for ( const script of page.querySelectorAll( "script[data-a-state]" ) ) {
			if ( !/scrollState/.test( script.getAttribute( "data-a-state" ) ) ) continue;
			try {
				const more = JSON.parse( script.textContent ).showMoreUrl;
				if ( more ) return at( more );
			} catch ( error ) { /* not the one */ }
		}
		const input = page.querySelector( "input.showMoreUrl, input[name=showMoreUrl]" );
		if ( input && input.value ) return at( input.value );
		const link = page.querySelector( "a.wl-see-more[href]" );
		return link ? at( link.getAttribute( "href" ) ) : "";
	},

	/* Zip: an Excel file, or the archive Amazon sends an order history in */

	async zip( bytes ) {
		const files = this.zipFiles( bytes );
		if ( files.has( "xl/workbook.xml" ) ) return this.excel( bytes , files );
		const tables = Array.from( files.keys() ).filter( ( name ) => /\.csv$/i.test( name ) );
		const name = tables.find( ( each ) => /retail\.?orderhistory/i.test( each ) ) || tables[ 0 ];
		if ( !name ) throw new Error( I18n.get( "import.unreadable" ) );
		return this.text( this.decode( await this.unpack( bytes , files.get( name ) ) ) , true );
	},

	// Name to place, from the directory at the archive's end.
	zipFiles( bytes ) {
		const view = new DataView( bytes.buffer , bytes.byteOffset , bytes.byteLength );
		const files = new Map();
		try {
			let end = bytes.length - 22;
			while ( view.getUint32( end , true ) !== 0x06054b50 ) end -= 1;
			let at = view.getUint32( end + 16 , true );
			for ( let left = view.getUint16( end + 10 , true ) ; left > 0 ; left -= 1 ) {
				if ( view.getUint32( at , true ) !== 0x02014b50 ) break;
				const nameLength = view.getUint16( at + 28 , true );
				const name = new TextDecoder().decode( bytes.subarray( at + 46 , at + 46 + nameLength ) );
				files.set( name , { method: view.getUint16( at + 10 , true ) , size: view.getUint32( at + 20 , true ) , start: view.getUint32( at + 42 , true ) } );
				at += 46 + nameLength + view.getUint16( at + 30 , true ) + view.getUint16( at + 32 , true );
			}
		} catch ( outOfRange ) {
			throw new Error( I18n.get( "import.unreadable" ) );
		}
		return files;
	},

	async unpack( bytes , file ) {
		const view = new DataView( bytes.buffer , bytes.byteOffset , bytes.byteLength );
		const start = file.start + 30 + view.getUint16( file.start + 26 , true ) + view.getUint16( file.start + 28 , true );
		const packed = bytes.subarray( start , start + file.size );
		if ( file.method === 0 ) return packed;
		if ( file.method !== 8 ) throw new Error( I18n.get( "import.unreadable" ) );
		const reader = new Blob( [ packed ] ).stream().pipeThrough( new DecompressionStream( "deflate-raw" ) ).getReader();
		const parts = [];
		let size = 0;
		for ( ;; ) {
			const { done , value } = await reader.read();
			if ( done ) break;
			size += value.length;
			// Counted as it unpacks: a small file can claim to be small and not be.
			if ( size > this.unpackedMax ) {
				await reader.cancel();
				throw new Error( I18n.get( "import.too_large" ) );
			}
			parts.push( value );
		}
		return new Uint8Array( await new Blob( parts ).arrayBuffer() );
	},

	// The first sheet, as rows of text.
	async excel( bytes , files ) {
		const read = async ( name ) => files.has( name )
			? new DOMParser().parseFromString( new TextDecoder().decode( await this.unpack( bytes , files.get( name ) ) ) , "application/xml" ) : null;
		const all = ( node , name ) => node ? Array.from( node.getElementsByTagNameNS( "*" , name ) ) : [];
		const [ book , links , strings ] = await Promise.all( [ read( "xl/workbook.xml" ) , read( "xl/_rels/workbook.xml.rels" ) , read( "xl/sharedStrings.xml" ) ] );
		const first = all( book , "sheet" )[ 0 ];
		const linkId = first && Array.from( first.attributes ).find( ( each ) => each.localName === "id" && each.name !== "id" );
		const link = linkId && all( links , "Relationship" ).find( ( each ) => each.getAttribute( "Id" ) === linkId.value );
		const target = link ? link.getAttribute( "Target" ) : "worksheets/sheet1.xml";
		const sheet = await read( target.startsWith( "/" ) ? target.slice( 1 ) : "xl/" + target );
		if ( !sheet ) throw new Error( I18n.get( "import.unreadable" ) );
		// Text in several runs is one string; its phonetic guide is not part of it.
		const joined = ( node ) => all( node , "t" ).filter( ( each ) => each.parentNode.localName !== "rPh" ).map( ( each ) => each.textContent ).join( "" );
		const shared = all( strings , "si" ).map( joined );
		const settings = all( book , "workbookPr" )[ 0 ];
		const table = all( sheet , "row" ).slice( 0 , this.rowsMax ).map( ( row ) => {
			const cells = [];
			all( row , "c" ).forEach( ( cell ) => {
				const letters = /^[A-Z]+/.exec( cell.getAttribute( "r" ) || "" );
				const index = letters ? Array.from( letters[ 0 ] ).reduce( ( sum , letter ) => sum * 26 + letter.charCodeAt( 0 ) - 64 , 0 ) - 1 : cells.length;
				if ( index > 200 ) return;
				const value = all( cell , "v" )[ 0 ];
				const type = cell.getAttribute( "t" );
				cells[ index ] = type === "inlineStr" ? joined( cell ) : !value ? "" : type === "s" ? shared[ Number( value.textContent ) ] || "" : type === "e" ? "" : value.textContent;
			} );
			return Array.from( cells , ( value ) => value === undefined ? "" : value );
		} ).filter( ( row ) => row.some( ( value ) => value.trim() !== "" ) );
		return this.fromTable( table , Boolean( settings ) && /^(1|true)$/.test( settings.getAttribute( "date1904" ) || "" ) );
	},
};
