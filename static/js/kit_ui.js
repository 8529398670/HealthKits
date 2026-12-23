// What every screen with kit items on it shares: how an item looks in a row,
// and what can be done to it. The server works out every number shown here
// (app/kits/stock.py), so the dashboard, a kit and the reorder list agree.
//
// A row is an Item from GET /api/kit-items: with kit_id, kit_name and access.
// Anything that changes one takes `refresh`, which reads the screen again.
const KitUI = {
	// The most one request may ask for.
	pageSize: 200,

	// A language.yaml line with its {names} filled in. Functions, so a "$&" in
	// somebody's item name stays as typed.
	say( key , values ) {
		return Object.entries( values || {} ).reduce(
			( text , entry ) => text.replace( "{" + entry[ 0 ] + "}" , () => String( entry[ 1 ] ) ) , I18n.get( key ) ).trim();
	},

	number( value ) {
		return Number( value ).toLocaleString( undefined , { maximumFractionDigits: 2 } );
	},

	amount( qty , unit ) {
		return this.say( "items.stock_only" , { have: this.number( qty ) , unit: unit || "" } );
	},

	// "2027-05-31" as people write it. Read as a day here, not as midnight UTC,
	// which is the day before in half the world.
	day( value ) {
		const parts = String( value ).split( "-" ).map( Number );
		return new Date( parts[ 0 ] , parts[ 1 ] - 1 , parts[ 2 ] ).toLocaleDateString( undefined , { year: "numeric" , month: "short" , day: "numeric" } );
	},

	viewOnly() {
		return document.documentElement.hasAttribute( "data-view-only" );
	},

	mayEdit( item ) {
		return item.access !== "view" && !this.viewOnly();
	},

	tones: {
		expired: "danger" , out: "danger" , low: "warning" , expiring: "warning" , on_order: "info",
		date_missing: "secondary" , expiring_later: "secondary" , ok: "success",
	},

	status( item ) {
		return Dom.badge( I18n.get( "items.status_" + item.status ) , this.tones[ item.status ] );
	},

	button( key , run , tone ) {
		return Dom.el( "button" , {
			class: "btn btn-sm btn-outline-" + ( tone || "secondary" ),
			attrs: { type: "button" , "data-write": "" },
			text: I18n.get( key ),
			on: { click: run },
		} );
	},

	small( text ) {
		return text ? Dom.el( "div" , { class: "small text-body-secondary" , text: text } ) : null;
	},

	cell( children , classes ) {
		return Dom.el( "td" , { class: classes || "" , children: children.filter( Boolean ) } );
	},

	kitLink( item ) {
		return Dom.el( "a" , { text: item.kit_name , attrs: { href: "/kits/" + item.kit_id } } );
	},

	// Its name, and under it the kit it is in or what kind of thing it is.
	nameCell( item , withKit ) {
		return this.cell( [ this.withPicture( item , [
			Dom.el( "div" , { class: "fw-semibold" , text: item.name } ),
			withKit ? Dom.el( "div" , { class: "small" , children: [ this.kitLink( item ) ] } ) : this.small( item.category ),
			withKit ? null : this.small( item.notes ),
		] ) ] , "text-break" );
	},

	// Where an item's picture is, or "" when nothing says which product it is.
	// The server fetches it from the store (app/kits/stores.py).
	pictureAddress( item , size ) {
		const product = item.asin ? null : KitImportParse.product( item.url );
		const asin = /^[A-Z0-9]{10}$/i.test( item.asin ) ? item.asin : product ? product.asin : "";
		if ( !item.image && !asin ) return "";
		return "/api/item-picture" + Api.query( { image: item.image || "" , asin: item.image ? "" : asin , size: size } );
	},

	// What is in a name cell, beside the item's picture. A press shows it larger.
	// A table with no picture at all leaves no room for them (style.css).
	withPicture( item , children ) {
		const none = () => Dom.el( "span" , { class: "kit-picture-none" , attrs: { "aria-hidden": "true" } , children: [ Dom.el( "i" , { class: "bi bi-image" } ) ] } );
		const address = this.pictureAddress( item , "small" );
		let picture = none();
		if ( address ) {
			const image = Dom.el( "img" , { attrs: { alt: "" , width: "40" , height: "40" , loading: "lazy" , decoding: "async" } } );
			picture = Dom.el( "button" , {
				class: "kit-picture",
				attrs: { type: "button" , "aria-label": this.say( "items.picture_label" , { name: item.name } ) },
				children: [ image ],
				on: { click: () => this.showPicture( item ) },
			} );
			image.addEventListener( "error" , () => picture.replaceWith( none() ) );
			image.src = address;
		}
		return Dom.el( "div" , { class: "kit-name" , children: [ picture , Dom.el( "div" , { class: "kit-name-text" , children: children.filter( Boolean ) } ) ] } );
	},

	// The small one stands in until the large one is here, or for good if it
	// does not come.
	showPicture( item ) {
		const element = Dom.get( "picture-modal" );
		const image = Dom.get( "picture-modal-image" );
		const large = new Image();
		Dom.text( Dom.get( "picture-modal-title" ) , item.name );
		image.alt = item.name;
		image.src = this.pictureAddress( item , "small" );
		image._wanted = large;
		large.addEventListener( "load" , () => { if ( image._wanted === large ) image.src = large.src; } );
		large.src = this.pictureAddress( item , "large" );
		bootstrap.Modal.getOrCreateInstance( element ).show();
	},

	// Each store's own search page, which the words go on the end of.
	stores: [
		[ "Amazon" , "https://www.amazon.com/s?k=" ],
		[ "Walmart" , "https://www.walmart.com/search?q=" ],
		[ "Target" , "https://www.target.com/s?searchTerm=" ],
		[ "Costco" , "https://www.costco.com/s?keyword=" ],
		[ "CVS" , "https://www.cvs.com/search?searchTerm=" ],
		[ "Walgreens" , "https://www.walgreens.com/search/results.jsp?Ntt=" ],
	],

	// What to search for: a store's name for a product runs on after its first
	// comma or dash with sizes and claims another store does not use.
	searchWords( name ) {
		const first = String( name ).split( /,\s|\s[-\u2013\u2014|]\s|\s?[([]/ , 1 )[ 0 ].trim();
		return ( first.length >= 4 ? first : String( name ) ).trim().split( /\s+/ ).slice( 0 , 8 ).join( " " );
	},

	findButton( item ) {
		const button = this.button( "items.find_button" , () => this.findInStores( item ) );
		button.removeAttribute( "data-write" );
		return button;
	},

	// Links that search each store for an item. The browser opens them: nothing
	// is asked of a store from here.
	findInStores( item ) {
		const input = Dom.get( "find-words" );
		const draw = () => {
			const words = input.value.trim();
			Dom.swap( Dom.get( "find-stores" ) , ...( words === "" ? [] : this.stores.map( ( [ name , address ] ) => Dom.el( "a" , {
				class: "btn btn-outline-secondary" , text: name ,
				attrs: { href: address + encodeURIComponent( words ) , target: "_blank" , rel: "noopener noreferrer" },
			} ) ) ) );
		};
		Dom.text( Dom.get( "find-modal-title" ) , this.say( "items.find_heading" , { name: item.name } ) );
		input.value = this.searchWords( item.name );
		input.oninput = draw;
		draw();
		bootstrap.Modal.getOrCreateInstance( Dom.get( "find-modal" ) ).show();
	},

	stockCell( item ) {
		const text = item.target_qty > 0
			? this.say( "items.stock" , { have: this.number( item.usable_qty ) , target: this.number( item.target_qty ) , unit: item.unit } )
			: this.amount( item.usable_qty , item.unit );
		const expired = item.expired_qty > 0
			? Dom.el( "div" , { class: "small text-danger" , text: this.say( "items.stock_expired" , { count: this.number( item.expired_qty ) } ) } )
			: null;
		return this.cell( [ Dom.el( "div" , { text: text } ) , expired ] );
	},

	// The date that matters first. A missing one is filled in right here, since
	// that is what an imported list leaves to do.
	dateCell( item , refresh ) {
		if ( item.never_expires ) return this.cell( [ Dom.el( "span" , { class: "text-body-secondary" , text: I18n.get( "items.no_date_needed" ) } ) ] );
		if ( item.lots.length === 0 ) return this.cell( [ Dom.el( "span" , { class: "text-body-secondary" , text: I18n.get( "items.no_stock_date" ) } ) ] );
		const dated = item.lots.filter( ( lot ) => lot.expires_on );
		const parts = [];
		if ( dated.length > 0 ) {
			parts.push( Dom.el( "div" , { class: item.expired_qty > 0 ? "text-danger" : "" , text: this.day( dated[ 0 ].expires_on ) } ) );
			if ( dated.length > 1 ) parts.push( this.small( this.say( "items.more_dates" , { count: dated.length - 1 } ) ) );
		}
		if ( item.date_missing ) parts.push( this.mayEdit( item ) ? this.dateInput( item , refresh ) : this.small( I18n.get( "items.date_prompt" ) ) );
		return this.cell( parts );
	},

	// Saved on leaving the field, not on each change: a date typed by hand passes
	// through years like 0002 on its way to 2027.
	dateInput( item , refresh ) {
		const input = Dom.el( "input" , {
			class: "form-control form-control-sm kit-date",
			attrs: { type: "date" , min: "1990-01-01" , max: "2200-12-31" , "aria-label": this.say( "items.date_label" , { name: item.name } ) , "data-write": "" },
		} );
		const save = async () => {
			if ( input.value === "" || !input.checkValidity() || input.readOnly ) return;
			input.readOnly = true;
			const lots = item.lots.map( ( lot ) => ( { qty: lot.qty , expires_on: lot.expires_on || input.value } ) );
			await this.stock( item , "count" , { lots: lots } , "undo.item_counted" , refresh );
			input.readOnly = false;
		};
		input.addEventListener( "blur" , () => { if ( input.isConnected ) save(); } );
		input.addEventListener( "keydown" , ( event ) => {
			if ( event.key === "Enter" ) save();
		} );
		return input;
	},

	// The unit of time that gives a number worth reading: 2 a week, not 0.29 a day.
	rate( item ) {
		if ( item.rate_per_day === null ) return I18n.get( "items.rate_none" );
		const [ key , days ] = [ [ "rate_day" , 1 ] , [ "rate_week" , 7 ] , [ "rate_month" , 30 ] , [ "rate_year" , 365 ] ]
			.find( ( each ) => item.rate_per_day * each[ 1 ] >= 1 ) || [ "rate_year" , 365 ];
		return this.say( "items." + key , { amount: this.number( Math.round( item.rate_per_day * days * 10 ) / 10 ) } );
	},

	useCell( item ) {
		return this.cell( [
			Dom.el( "div" , { class: item.rate_per_day === null ? "small text-body-secondary" : "" , text: this.rate( item ) } ),
			item.runs_out_on ? this.small( this.say( "items.runs_out" , { date: this.day( item.runs_out_on ) } ) ) : null,
		] );
	},

	// The two that fit what is wrong with it stay in the row, the rest fold away.
	actionsCell( item , refresh ) {
		if ( !this.mayEdit( item ) ) {
			return this.cell( [ Dom.rowActions( item.name , [
				this.findButton( item ),
				this.historyButton( item ),
				this.viewOnly() ? null : this.button( "items.copy_button" , () => this.copy( item , refresh ) ),
			] ) ] );
		}
		const use = item.usable_qty > 0 ? this.button( "items.use_button" , () => this.stock( item , "use" , { qty: Math.min( 1 , item.usable_qty ) } , "undo.item_used" , refresh ) ) : null;
		const discard = item.expired_qty > 0 ? this.button( "items.discard_button" , () => this.stock( item , "discard" , {} , "undo.item_discarded" , refresh ) , "danger" ) : null;
		const restock = item.order
			? this.button( "items.receive_button" , () => this.restock( item , refresh ) )
			: this.button( "items.restock_button" , () => this.restock( item , refresh ) );
		const first = discard ? [ discard , restock , use ] : [ use , restock ];
		return this.cell( [ Dom.rowActions( item.name , first.concat( [
			item.usable_qty > 1 ? this.button( "items.use_some_button" , () => this.useSome( item , refresh ) ) : null,
			item.order
				? this.button( "items.unorder_button" , () => this.order( item , null , refresh ) )
				: this.button( "items.order_button" , () => this.askOrder( item , refresh ) ),
			this.button( "items.count_button" , () => this.count( item , refresh ) ),
			this.button( "items.edit_button" , () => this.edit( item , refresh ) ),
			this.button( "items.move_button" , () => this.move( item , refresh ) ),
			this.button( "items.copy_button" , () => this.copy( item , refresh ) ),
			this.findButton( item ),
			this.historyButton( item ),
			this.button( "items.remove_button" , () => this.remove( item , refresh ) , "danger" ),
		] ) ) ] );
	},

	path( item , verb ) {
		return "/api/kits/" + item.kit_id + "/items/" + item.id + ( verb ? "/" + verb : "" );
	},

	// Runs work and reads the screen again; says why if it was refused.
	async attempt( work , refresh ) {
		try {
			await work();
		} catch ( error ) {
			App.showError( Dom.worded( error ) );
			// It may have been refused because this screen is behind.
			if ( error.status === 404 || error.status === 409 ) await refresh();
			return false;
		}
		await refresh();
		return true;
	},

	// Use, restock, discard and count: each answers a change_id that takes it
	// back. Doing it over gives a new one.
	async sendStock( item , verb , body , label , refresh ) {
		let change = ( await Api.post( this.path( item , verb ) , body ) ).change_id;
		Undo.record( {
			label: I18n.get( label ),
			toast: true,
			undo: async () => { await Api.post( this.path( item , "undo" ) , { change_id: change } ); await refresh(); },
			redo: async () => { change = ( await Api.post( this.path( item , verb ) , body ) ).change_id; await refresh(); },
		} );
	},

	stock( item , verb , body , label , refresh ) {
		return this.attempt( () => this.sendStock( item , verb , body , label , refresh ) , refresh );
	},

	async useSome( item , refresh ) {
		const done = await Dom.form( {
			title: this.say( "items.use_heading" , { name: item.name } ),
			fields: [ { name: "qty" , label: I18n.get( "items.use_label" ) , type: "number" , value: 1 , min: 0.01 , max: item.usable_qty , step: "any" , required: true } ],
			save: ( values ) => this.sendStock( item , "use" , { qty: values.qty } , "undo.item_used" , refresh ),
		} );
		if ( done ) await refresh();
	},

	// Lines of quantity and date. One box with two dates printed on its contents
	// is two lines.
	lotsField( lots , item ) {
		const rows = Dom.el( "div" , { class: "vstack gap-2" } );
		const never = Boolean( item && item.never_expires );
		const add = ( lot ) => {
			const qty = Dom.el( "input" , { class: "form-control" , attrs: { type: "number" , min: "0" , max: "100000" , step: "any" , "aria-label": I18n.get( "items.lots_qty" ) } } );
			qty.value = lot.qty === null ? "" : lot.qty;
			const date = Dom.el( "input" , { class: "form-control" , attrs: { type: "date" , min: "1990-01-01" , max: "2200-12-31" , "aria-label": I18n.get( "items.lots_date" ) } } );
			date.value = lot.expires_on || "";
			const line = Dom.el( "div" , { class: "input-group" , children: [ qty , date ] } );
			if ( !never || lots.length > 1 ) line.appendChild( Dom.el( "button" , {
				class: "btn btn-outline-secondary",
				attrs: { type: "button" , "aria-label": I18n.get( "items.lots_remove" ) , title: I18n.get( "items.lots_remove" ) },
				children: [ Dom.el( "i" , { class: "bi bi-x-lg" , attrs: { "aria-hidden": "true" } } ) ],
				on: { click: () => { line.remove(); } },
			} ) );
			Dom.show( date , !never || Boolean( lot.expires_on ) );
			line.read = () => ( { qty: Number( qty.value || 0 ) , expires_on: date.value || null } );
			rows.appendChild( line );
			return qty;
		};
		( lots.length > 0 ? lots : [ { qty: null , expires_on: null } ] ).forEach( add );
		const hint = item && item.shelf_months && !never ? this.say( "items.lots_hint" , { months: item.shelf_months } ) : "";
		return {
			name: "lots",
			type: "custom",
			help: never ? "" : [ I18n.get( "items.lots_help" ) , hint ].filter( Boolean ).join( " " ),
			element: Dom.el( "fieldset" , { children: [
				Dom.el( "legend" , { class: "form-label fs-6" , text: I18n.get( never ? "items.lots_qty" : "items.lots_label" ) } ),
				rows,
				...( never ? [] : [ Dom.el( "button" , {
					class: "btn btn-sm btn-outline-secondary mt-2",
					attrs: { type: "button" },
					text: I18n.get( "items.lots_add" ),
					on: { click: () => add( { qty: null , expires_on: null } ).focus() },
				} ) ] ),
			] } ),
			read: () => Array.from( rows.children ).map( ( line ) => line.read() ).filter( ( lot ) => lot.qty > 0 ),
		};
	},

	async restock( item , refresh ) {
		const arriving = Boolean( item.order );
		const qty = arriving ? item.order.qty : item.suggested_qty || Math.max( item.target_qty - item.usable_qty , 1 );
		const done = await Dom.form( {
			title: this.say( arriving ? "items.receive_heading" : "items.restock_heading" , { name: item.name } ),
			submit: I18n.get( "items.restock_button" ),
			fields: [ this.lotsField( [ { qty: qty , expires_on: null } ] , item ) ],
			save: ( values ) => {
				if ( values.lots.length === 0 ) throw new Error( "bad_quantity" );
				return this.sendStock( item , "restock" , { lots: values.lots , received: arriving } , "undo.item_restocked" , refresh );
			},
		} );
		if ( done ) await refresh();
	},

	async count( item , refresh ) {
		const done = await Dom.form( {
			title: this.say( "items.count_heading" , { name: item.name } ),
			fields: [ this.lotsField( item.lots , item ) ],
			save: ( values ) => this.sendStock( item , "count" , { lots: values.lots } , "undo.item_counted" , refresh ),
		} );
		if ( done ) await refresh();
	},

	sendOrder( item , order , refresh ) {
		return this.sendOrders( [ { item: item , order: order } ] , refresh );
	},

	// Several items' orders as one step to undo. One refused part way leaves the
	// ones before it ordered, and those can still be undone.
	async sendOrders( orders , refresh ) {
		const send = ( item , value ) => Api.post( this.path( item , "order" ) , value ? { qty: value.qty , ordered_on: value.ordered_on || Api.localDate() } : { qty: null } );
		const sent = [];
		try {
			for ( const each of orders ) {
				await send( each.item , each.order );
				sent.push( { ...each , before: each.item.order } );
			}
		} finally {
			if ( sent.length > 0 ) Undo.record( {
				label: I18n.get( sent[ 0 ].order ? "undo.item_ordered" : "undo.item_unordered" ),
				toast: true,
				undo: async () => { for ( const each of sent ) await send( each.item , each.before ); await refresh(); },
				redo: async () => { for ( const each of sent ) await send( each.item , each.order ); await refresh(); },
			} );
		}
	},

	order( item , order , refresh ) {
		return this.attempt( () => this.sendOrder( item , order , refresh ) , refresh );
	},

	async askOrder( item , refresh ) {
		const done = await Dom.form( {
			title: this.say( "items.order_heading" , { name: item.name } ),
			submit: I18n.get( "items.order_button" ),
			fields: [ { name: "qty" , label: I18n.get( "items.order_label" ) , type: "number" , min: 0.01 , max: 100000 , step: "any" , required: true , value: item.suggested_qty || item.pack_size } ],
			save: ( values ) => this.sendOrder( item , { qty: values.qty } , refresh ),
		} );
		if ( done ) await refresh();
	},

	itemFields( item ) {
		const rate = item.manual_rate || {};
		const field = ( name , key , extra ) => Object.assign( { name: name , label: I18n.get( "items.field_" + key ) } , extra );
		return [
			field( "name" , "name" , { value: item.name , required: true , maxLength: 160 } ),
			field( "category" , "category" , { value: item.category , maxLength: 60 } ),
			field( "unit" , "unit" , { value: item.unit , maxLength: 30 , help: I18n.get( "items.field_unit_help" ) } ),
			field( "target_qty" , "target" , { value: item.target_qty , type: "number" , min: 0 , max: 100000 , step: "any" } ),
			field( "never_expires" , "never" , { value: item.never_expires , type: "checkbox" } ),
			field( "reorder_at" , "reorder_at" , { value: item.reorder_at , type: "number" , min: 0 , max: 100000 , step: "any" , help: I18n.get( "items.field_reorder_at_help" ) } ),
			field( "pack_size" , "pack" , { value: item.pack_size , type: "number" , min: 0.01 , max: 100000 , step: "any" } ),
			field( "lead_days" , "lead" , { value: item.lead_days , type: "number" , min: 0 , max: 365 } ),
			field( "rate_qty" , "rate_qty" , { value: rate.qty , type: "number" , min: 0.01 , max: 100000 , step: "any" } ),
			field( "rate_days" , "rate_days" , { value: rate.days , type: "number" , min: 1 , max: 3650 , help: I18n.get( "items.field_rate_help" ) } ),
			field( "url" , "url" , { value: item.url , type: "url" , maxLength: 2000 } ),
			field( "price" , "price" , { value: item.price , type: "number" , min: 0 , max: 1000000 , step: "any" } ),
			field( "notes" , "notes" , { value: item.notes , type: "textarea" , maxLength: 1000 } ),
		];
	},

	// What the form gave, as the routes take it. A number left empty goes back to
	// what an item starts with.
	itemBody( values ) {
		const { rate_qty , rate_days , lots , ...body } = values;
		if ( ( rate_qty === null ) !== ( rate_days === null ) ) throw new Error( I18n.get( "items.field_rate_help" ) );
		body.manual_rate = rate_qty === null ? null : { qty: rate_qty , days: rate_days };
		body.target_qty = body.target_qty === null ? 0 : body.target_qty;
		body.pack_size = body.pack_size === null ? 1 : body.pack_size;
		body.lead_days = body.lead_days === null ? 7 : body.lead_days;
		if ( lots ) body.lots = lots;
		return body;
	},

	async add( kitId , refresh ) {
		const blank = { target_qty: 1 , pack_size: 1 , lead_days: 7 , never_expires: false };
		const fields = this.itemFields( blank );
		fields.splice( 4 , 0 , this.lotsField( [] , null ) );
		const done = await Dom.form( {
			title: I18n.get( "items.add_heading" ),
			submit: I18n.get( "items.add_button" ),
			fields: fields,
			save: async ( values ) => {
				const made = ( await Api.post( "/api/kits/" + kitId + "/items" , this.itemBody( values ) ) ).item;
				this.recordPresence( { id: made.id , kit_id: kitId } , "undo.item_added" , true , refresh );
			},
		} );
		if ( done ) await refresh();
	},

	// Adding and removing undo each other.
	recordPresence( item , label , added , refresh ) {
		const set = async ( there ) => { await Api.post( this.path( item , there ? "restore" : "delete" ) ); await refresh(); };
		Undo.record( { label: I18n.get( label ) , toast: true , undo: () => set( !added ) , redo: () => set( added ) } );
	},

	// The other kits an item can go to, as options, or null after saying why
	// there are none.
	async otherKits( item , none ) {
		try {
			const kits = ( await this.all( "/api/kits" , "kits" , {} ) ).filter( ( kit ) => kit.access !== "view" && kit.id !== item.kit_id );
			if ( kits.length > 0 ) return kits.map( ( kit ) => ( { value: kit.id , label: kit.name } ) );
			App.showError( I18n.get( none ) );
		} catch ( error ) {
			App.showError( Dom.worded( error ) );
		}
		return null;
	},

	async copy( item , refresh ) {
		const kits = await this.otherKits( item , "items.copy_none" );
		if ( !kits ) return;
		const done = await Dom.form( {
			title: this.say( "items.copy_heading" , { name: item.name } ),
			submit: I18n.get( "items.copy_button" ),
			fields: [
				{ name: "to" , label: I18n.get( "items.copy_label" ) , type: "select" , options: kits },
				{ name: "with_stock" , label: I18n.get( "items.copy_stock" ) , type: "checkbox" },
			],
			save: async ( values ) => {
				const made = ( await Api.post( this.path( item , "copy" ) , { to_kit_id: values.to , with_stock: values.with_stock } ) ).item;
				this.recordPresence( { id: made.id , kit_id: values.to } , "undo.item_copied" , true , refresh );
			},
		} );
		if ( done ) await refresh();
	},

	async move( item , refresh ) {
		const kits = await this.otherKits( item , "items.move_none" );
		if ( !kits ) return;
		const send = ( from , to ) => Api.post( "/api/kits/" + from + "/items/" + item.id + "/move" , { to_kit_id: to } );
		const done = await Dom.form( {
			title: this.say( "items.move_heading" , { name: item.name } ),
			submit: I18n.get( "items.move_button" ),
			fields: [ { name: "to" , label: I18n.get( "items.move_label" ) , type: "select" , options: kits } ],
			save: async ( values ) => {
				await send( item.kit_id , values.to );
				Undo.record( {
					label: I18n.get( "undo.item_moved" ),
					toast: true,
					undo: async () => { await send( values.to , item.kit_id ); await refresh(); },
					redo: async () => { await send( item.kit_id , values.to ); await refresh(); },
				} );
			},
		} );
		if ( done ) await refresh();
	},

	remove( item , refresh ) {
		return this.attempt( async () => {
			await Api.post( this.path( item , "delete" ) );
			this.recordPresence( item , "undo.item_removed" , false , refresh );
		} , refresh );
	},

	async edit( item , refresh ) {
		const names = [ "name" , "category" , "unit" , "notes" , "target_qty" , "reorder_at" , "pack_size" , "lead_days" , "never_expires" , "manual_rate" , "url" , "price" ];
		const before = Object.fromEntries( names.map( ( name ) => [ name , item[ name ] ] ) );
		const done = await Dom.form( {
			title: this.say( "items.edit_heading" , { name: item.name } ),
			fields: this.itemFields( item ),
			save: async ( values ) => {
				const after = this.itemBody( values );
				let rev = ( await Api.post( this.path( item ) , { ...after , expect_rev: item.rev } ) ).item.rev;
				const put = async ( fields ) => {
					rev = ( await Api.post( this.path( item ) , { ...fields , expect_rev: rev } ) ).item.rev;
					await refresh();
				};
				Undo.record( { label: I18n.get( "undo.item_changed" ) , toast: true , undo: () => put( before ) , redo: () => put( after ) } );
			},
		} );
		if ( done ) await refresh();
	},

	historyButton( item ) {
		const button = this.button( "items.history_button" , () => this.history( item ) );
		button.removeAttribute( "data-write" );
		return button;
	},

	async history( item ) {
		let found;
		try {
			found = ( await Api.request( this.path( item ) ) ).history;
		} catch ( error ) {
			App.showError( Dom.worded( error ) );
			return;
		}
		const list = found.length === 0
			? Dom.el( "p" , { class: "mb-0" , text: I18n.get( "items.history_empty" ) } )
			: Dom.el( "ul" , { class: "list-unstyled vstack gap-2 mb-0" , children: found.map( ( entry ) => Dom.el( "li" , { children: [
				Dom.el( "div" , { text: this.say( "items.history_" + entry.kind , { qty: this.amount( entry.qty , item.unit ) } ) } ),
				Dom.el( "div" , { class: "small text-body-secondary" , children: [ Dom.el( "span" , { text: entry.by_name + " " } ) , Dom.when( entry.at ) ] } ),
			] } ) ) } );
		await Dom.form( {
			title: this.say( "items.history_heading" , { name: item.name } ),
			submit: I18n.get( "items.history_done" ),
			fields: [ { name: "history" , type: "custom" , element: list , read: () => null } ],
			save: () => true,
		} );
	},

	// Every page of a list, for what has to have all of it (a shopping list to
	// copy, the kits to pick from).
	async all( path , field , fields ) {
		const rows = [];
		let offset = 0;
		while ( offset !== null ) {
			const page = await Api.request( path + Api.query( { ...fields , limit: this.pageSize , offset: offset } ) );
			rows.push( ...page[ field ] );
			offset = page.next;
		}
		return rows;
	},

	// Fills one table of items.
	load( table , fields , renderRow ) {
		const params = Pager.params( table );
		return Pager.load( table , "items" , ( offset ) => Api.request( "/api/kit-items" + Api.query( { ...params , ...fields , limit: this.pageSize , offset: offset || 0 } ) ) , renderRow );
	},

	// A live refresh would take away a field somebody is typing in, or a menu
	// they have open.
	holding( panel ) {
		const active = document.activeElement;
		const typing = active && active.matches( "input:not([type=search]), select, textarea" ) && Dom.get( panel ).contains( active );
		return Boolean( typing || document.querySelector( ".modal.show, .dropdown-menu.show" ) );
	},

	// When the screen in front last began reading itself. Each refresh sets it.
	started: 0,

	// A screen that shows kits: read when it is opened, and again when they change.
	// What was changed here comes back as a change too, and the screen reads
	// itself after that anyway: a read begun since the news arrived covers it.
	watch( screen , panel , refresh ) {
		const catchUp = async () => {
			const heard = performance.now();
			await new Promise( ( done ) => { window.setTimeout( done , 400 ); } );
			if ( this.started < heard ) await refresh();
		};
		Changes.watch( "kits" , { screen: screen , refresh: catchUp , hold: () => this.holding( panel ) } );
		window.addEventListener( "nav" , ( event ) => {
			if ( event.detail.screen === screen ) refresh();
		} );
	},
};
