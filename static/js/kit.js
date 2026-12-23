// One kit, at /kits/<id>: what it is, what is in it, and who else has it.
const Kit = {
	id: "",
	kit: null,
	me: null,
	// Who a kit can be shared with, read once for each kit opened.
	people: null,

	init( me ) {
		this.me = me;
		Dom.show( Dom.get( "kit-panel" ) , true );
		Pager.sortable( "kit-table" , () => this.loadItems() );
		Pager.search( "kit-table" , "kit-search" , () => this.loadItems() );
		Dom.onPress( Dom.get( "kit-add" ) , () => KitUI.add( this.id , () => this.refresh() ) );
		Dom.onSubmit( Dom.get( "kit-share-form" ) , this.onShare.bind( this ) );
		window.addEventListener( "nav" , ( event ) => {
			const here = event.detail.screen === "kit";
			document.documentElement.classList.toggle( "printing-kit" , here );
			if ( !here || !event.detail.item || event.detail.item === this.id ) return;
			// Another kit: the last one's rows and search do not belong to it.
			this.id = event.detail.item;
			this.kit = null;
			this.people = null;
			Dom.get( "kit-search" ).value = "";
			Dom.show( Dom.get( "kit-body" ) , false );
			Dom.show( Dom.get( "kit-missing" ) , false );
			Dom.show( Dom.get( "kit-loading" ) , true );
			Pager.reset( "kit-table" );
		} );
		KitUI.watch( "kit" , "kit-panel" , () => this.refresh() );
	},

	path( verb ) {
		return "/api/kits/" + this.id + ( verb ? "/" + verb : "" );
	},

	async refresh() {
		KitUI.started = performance.now();
		const id = this.id;
		if ( id === "" ) return;
		let kit;
		try {
			kit = await Api.request( this.path() );
		} catch ( error ) {
			if ( id !== this.id ) return;
			Dom.show( Dom.get( "kit-loading" ) , false );
			if ( error.status === 404 ) {
				Dom.show( Dom.get( "kit-body" ) , false );
				Dom.show( Dom.get( "kit-missing" ) , true );
			} else App.showError( Dom.worded( error ) );
			return;
		}
		if ( id !== this.id ) return;
		this.kit = kit;
		this.renderDetails();
		this.renderPrint();
		await Promise.all( [ this.loadItems() , this.renderSharing() ] );
		Dom.show( Dom.get( "kit-missing" ) , false );
		Dom.show( Dom.get( "kit-loading" ) , false );
		Dom.show( Dom.get( "kit-body" ) , true );
	},

	loadItems() {
		return KitUI.load( "kit-table" , { kit_id: this.id } , this.renderRow.bind( this ) );
	},

	renderRow( item ) {
		const refresh = () => this.refresh();
		Dom.get( "kit-table" ).querySelector( "tbody" ).appendChild( Dom.el( "tr" , { attrs: { "data-key": item.id } , children: [
			KitUI.nameCell( item , false ),
			KitUI.cell( [ KitUI.status( item ) ] ),
			KitUI.stockCell( item ),
			KitUI.dateCell( item , refresh ),
			KitUI.useCell( item ),
			KitUI.actionsCell( item , refresh ),
		] } ) );
	},

	async change( fields ) {
		const before = Object.fromEntries( Object.keys( fields ).map( ( name ) => [ name , this.kit[ name ] ] ) );
		const path = this.path();
		let rev = this.kit.rev;
		const put = async ( values ) => {
			const kit = await Api.post( path , { ...values , expect_rev: rev } );
			rev = kit.rev;
			return kit;
		};
		this.kit = await put( fields );
		this.renderPrint();
		Undo.record( {
			label: I18n.get( "undo.kit_changed" ),
			undo: async () => { await put( before ); await this.refresh(); },
			redo: async () => { await put( fields ); await this.refresh(); },
		} );
	},

	// A detail that edits where it sits, or plain text for someone who only looks.
	detail( name , maxLength , optional ) {
		const value = this.kit[ name ];
		if ( !KitUI.mayEdit( this.kit ) ) return Dom.el( "span" , { class: "text-break" , text: value } );
		return Dom.editable( value , {
			label: I18n.get( "kits.field_" + name ),
			maxLength: maxLength,
			optional: optional,
			placeholder: I18n.get( "kit.add_text" ),
			save: async ( next ) => {
				await this.change( { [ name ]: next } );
				return this.kit[ name ];
			},
		} );
	},

	renderDetails() {
		const kit = this.kit;
		const edit = KitUI.mayEdit( kit );
		const own = kit.access === "owner";
		Dom.swap( Dom.get( "kit-name" ) , this.detail( "name" , 80 , false ) );
		Dom.swap( Dom.get( "kit-badges" ) , ...Kits.badges( kit.summary ) , own ? null : Dom.el( "span" , { class: "small text-body-secondary" , text: KitUI.say( "kits.shared_by" , { name: kit.owner_name } ) } ) );
		const rows = [ [ "situation" , 60 ] , [ "location" , 120 ] , [ "notes" , 2000 ] ]
			.filter( ( [ name ] ) => edit || kit[ name ] )
			.flatMap( ( [ name , maxLength ] ) => [
				Dom.el( "dt" , { class: "col-sm-3 col-xl-2 fw-normal text-body-secondary" , text: I18n.get( "kit." + name ) } ),
				Dom.el( "dd" , { class: "col-sm-9 col-xl-10 mb-1" , children: [ this.detail( name , maxLength , true ) ] } ),
			] );
		Dom.swap( Dom.get( "kit-details" ) , ...rows );
		Dom.text( Dom.get( "kit-checked" ) , Kits.checked( kit ) );

		const button = ( key , run , write , tone ) => {
			const made = KitUI.button( key , run , tone );
			if ( !write ) made.removeAttribute( "data-write" );
			return made;
		};
		Dom.swap( Dom.get( "kit-actions" ) , Dom.rowActions( kit.name , [
			edit ? button( "kit.check_button" , () => this.markChecked() , true ) : null,
			button( "kit.print_button" , () => window.print() , false ),
			KitUI.viewOnly() ? null : button( "kit.duplicate_button" , () => this.duplicate() , true ),
			button( "kit.export_csv_button" , () => this.exportCsv() , false ),
			button( "kit.export_json_button" , () => this.exportJson() , false ),
			own && edit ? button( "kit.delete_button" , () => this.remove() , true , "danger" ) : null,
			!own && !this.me.viewing ? button( "kit.leave_button" , () => this.leave() , true , "danger" ) : null,
		] ) );
		Dom.show( Dom.get( "kit-add" ) , edit );
	},

	async markChecked() {
		const path = this.path( "checked" );
		const before = this.kit.last_checked_on;
		const day = Api.localDate();
		const refresh = () => this.refresh();
		await KitUI.attempt( async () => {
			await Api.post( path , { day: day } );
			Undo.record( {
				label: I18n.get( "undo.kit_checked" ),
				toast: true,
				undo: async () => { await Api.post( path , { day: before } ); await refresh(); },
				redo: async () => { await Api.post( path , { day: day } ); await refresh(); },
			} );
		} , refresh );
	},

	async duplicate() {
		let made = null;
		await Dom.form( {
			title: I18n.get( "kit.duplicate_heading" ),
			submit: I18n.get( "kit.duplicate_submit" ),
			fields: [
				{ name: "name" , label: I18n.get( "kits.field_name" ) , value: KitUI.say( "kit.copy_name" , { name: this.kit.name } ).slice( 0 , 80 ) , required: true , maxLength: 80 },
				{ name: "with_stock" , label: I18n.get( "kit.duplicate_stock" ) , type: "checkbox" },
			],
			save: async ( values ) => { made = await Api.post( this.path( "duplicate" ) , values ); },
		} );
		if ( !made ) return;
		Kits.recordMade( made.id );
		Nav.go( "/kits/" + made.id );
	},

	async remove() {
		const id = this.id;
		const set = async ( there ) => {
			await Api.post( "/api/kits/" + id + ( there ? "/restore" : "/delete" ) );
			Nav.go( there ? "/kits/" + id : "/kits" );
		};
		try {
			await set( false );
		} catch ( error ) {
			App.showError( Dom.worded( error ) );
			return;
		}
		Undo.record( { label: I18n.get( "undo.kit_deleted" ) , toast: true , screen: null , undo: () => set( true ) , redo: () => set( false ) } );
	},

	async leave() {
		if ( !await Dom.confirm( I18n.get( "kit.leave_confirm" ) ) ) return;
		try {
			await Api.post( this.path( "share/" + this.me.id + "/remove" ) );
		} catch ( error ) {
			App.showError( Dom.worded( error ) );
			return;
		}
		Nav.go( "/kits" );
	},

	fileName( ending ) {
		return ( this.kit.name.replace( /[^\p{L}\p{N}]+/gu , "-" ).replace( /^-+|-+$/g , "" ) || "kit" ) + ending;
	},

	async exported() {
		try {
			return await Api.request( this.path( "export" ) );
		} catch ( error ) {
			App.showError( Dom.worded( error ) );
			return null;
		}
	},

	async exportJson() {
		const kit = await this.exported();
		if ( kit ) Dom.download( this.fileName( ".json" ) , JSON.stringify( kit , null , "\t" ) + "\n" );
	},

	// One line for each lot, as a spreadsheet wants it, with headings the import
	// knows. A text starting like a formula gets an apostrophe, or opening the
	// file could run something a shared kit's other editor typed.
	async exportCsv() {
		const kit = await this.exported();
		if ( !kit ) return;
		const cell = ( value ) => {
			let text = value == null ? "" : String( value );
			if ( typeof value === "string" && /^[=+\-@\t\r]/.test( text ) ) text = "'" + text;
			return /[",\r\n]/.test( text ) ? "\"" + text.replace( /"/g , "\"\"" ) + "\"" : text;
		};
		const lines = [ [ "Name" , "Quantity" , "Unit" , "Expires" , "Keep" , "Category" , "Price" , "Link" , "ASIN" , "Notes" ] ];
		kit.items.forEach( ( item ) => ( item.lots.length > 0 ? item.lots : [ { qty: 0 , expires_on: null } ] ).forEach( ( lot ) => lines.push( [
			item.name , lot.qty , item.unit , item.never_expires ? "Never" : lot.expires_on , item.target_qty , item.category , item.price , item.url , item.asin , item.notes,
		] ) ) );
		// The mark at the start is what makes Excel read it as UTF-8.
		Dom.download( this.fileName( ".csv" ) , "\ufeff" + lines.map( ( line ) => line.map( cell ).join( "," ) ).join( "\r\n" ) + "\r\n" );
	},

	// The paper version, kept up to date so the browser's own Print works too.
	renderPrint() {
		const kit = this.kit;
		const head = [ "print_item" , "print_have" , "print_keep" , "print_date" ].map( ( key ) => Dom.el( "th" , { text: I18n.get( "kit." + key ) , attrs: { scope: "col" } } ) );
		const rows = kit.items.map( ( item ) => Dom.el( "tr" , { children: [
			Dom.el( "td" , { class: "kit-print-box" } ),
			Dom.el( "td" , { text: item.name } ),
			Dom.el( "td" , { text: KitUI.amount( item.usable_qty + item.expired_qty , item.unit ) } ),
			Dom.el( "td" , { text: KitUI.number( item.target_qty ) } ),
			Dom.el( "td" , { text: item.never_expires ? I18n.get( "items.no_date_needed" ) : item.lots.filter( ( lot ) => lot.expires_on ).map( ( lot ) => KitUI.day( lot.expires_on ) ).join( ", " ) } ),
		] } ) );
		Dom.swap( Dom.get( "kit-print" ),
			Dom.el( "h1" , { text: kit.name } ),
			Dom.el( "p" , { text: [ kit.situation , kit.location , this.kit.last_checked_on ? Kits.checked( kit ) : "" ].filter( Boolean ).join( ", " ) } ),
			Dom.el( "table" , { children: [
				Dom.el( "thead" , { children: [ Dom.el( "tr" , { children: [ Dom.el( "td" ) ].concat( head ) } ) ] } ),
				Dom.el( "tbody" , { children: rows } ),
			] } ),
			Dom.el( "p" , { class: "kit-print-foot" , text: I18n.get( "kit.print_checked" ) } ),
		);
	},

	async renderSharing() {
		const own = this.kit.access === "owner" && !KitUI.viewOnly();
		Dom.show( Dom.get( "kit-sharing" ) , own );
		if ( !own ) return;
		if ( !this.people ) this.people = await KitUI.all( "/api/team" , "members" , {} ).catch( () => null );
		const people = this.people || [];
		const has = new Set( this.kit.shares.map( ( share ) => share.user_id ) );
		const left = people.filter( ( person ) => person.id !== this.me.id && !has.has( person.id ) );
		const select = Dom.get( "kit-share-person" );
		const chosen = select.value;
		Dom.swap( select , ...left.map( ( person ) => Dom.el( "option" , { text: person.display_name , attrs: { value: String( person.id ) } } ) ) );
		if ( left.some( ( person ) => String( person.id ) === chosen ) ) select.value = chosen;
		Dom.show( Dom.get( "kit-share-form" ) , left.length > 0 );
		Dom.text( Dom.get( "kit-share-note" ) , left.length > 0 ? "" : I18n.get( has.size > 0 ? "kit.share_everyone" : "kit.share_nobody" ) );
		Dom.swap( Dom.get( "kit-shares" ) , ...this.kit.shares.map( ( share ) => this.shareRow( share ) ) );
	},

	shareRow( share ) {
		const access = Dom.el( "select" , {
			class: "form-select form-select-sm w-auto",
			attrs: { "aria-label": I18n.get( "kit.share_access" ) + " (" + share.display_name + ")" },
			children: [ "view" , "edit" ].map( ( each ) => Dom.el( "option" , { text: I18n.get( "kit.share_" + each ) , attrs: { value: each } } ) ),
		} );
		access.value = share.access;
		access.addEventListener( "change" , () => this.share( share.user_id , access.value , share.display_name ) );
		return Dom.el( "li" , { class: "d-flex flex-wrap align-items-center gap-2" , attrs: { "data-key": "share-" + share.user_id } , children: [
			Dom.el( "span" , { class: "me-auto text-break" , text: share.display_name } ),
			access,
			KitUI.button( "kit.share_remove" , () => this.unshare( share ) , "danger" ),
		] } );
	},

	async share( userId , access , name ) {
		const done = await KitUI.attempt( () => Api.post( this.path( "share" ) , { user_id: userId , access: access } ) , () => this.refresh() );
		if ( done ) Dom.toast( KitUI.say( "kit.shared" , { name: name } ) , "ok" );
	},

	async unshare( share ) {
		const done = await KitUI.attempt( () => Api.post( this.path( "share/" + share.user_id + "/remove" ) ) , () => this.refresh() );
		if ( done ) Dom.toast( KitUI.say( "kit.unshared" , { name: share.display_name } ) , "ok" );
	},

	async onShare( event ) {
		event.preventDefault();
		const select = Dom.get( "kit-share-person" );
		const name = select.selectedOptions.length > 0 ? select.selectedOptions[ 0 ].textContent : "";
		await this.share( Number( select.value ) , Dom.get( "kit-share-access" ).value , name );
	},
};
