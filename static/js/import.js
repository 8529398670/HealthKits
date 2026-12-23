// The Import screen: read a list, check every row, save the ones kept. Nothing
// reaches the server before Save, but an Amazon link's address, which the
// server has to fetch because a browser may not. Parsing: kit_import_parse.js.
const Import = {
	// Pages of one Amazon list, and rows drawn at once.
	pagesMax: 20,
	shownMax: 200,
	batch: 200,
	found: null,
	rows: [],
	kits: [],
	existing: new Set(),

	init( me ) {
		// Nothing here is for someone who only looks.
		if ( me.role === "viewer" || me.viewing ) return;
		Dom.show( Dom.get( "import-panel" ) , true );
		Dom.onSubmit( Dom.get( "import-form" ) , ( event ) => {
			event.preventDefault();
			return this.readText();
		} );
		Dom.get( "import-file" ).addEventListener( "change" , ( event ) => this.readFile( event.target.files[ 0 ] ) );
		this.watchDrops( Dom.get( "import-panel" ) );
		Dom.typed( Dom.get( "import-search" ) , () => this.renderRows() );
		Dom.get( "import-order" ).addEventListener( "change" , () => this.remap() );
		Dom.get( "import-kit" ).addEventListener( "change" , () => this.pickKit() );
		Dom.onPress( Dom.get( "import-all" ) , () => this.tickAll( true ) );
		Dom.onPress( Dom.get( "import-none" ) , () => this.tickAll( false ) );
		Dom.onPress( Dom.get( "import-save" ) , () => this.save() );
		Fresh.holdWhile( () => this.rows.length > 0 );
		window.addEventListener( "beforeunload" , ( event ) => {
			if ( this.rows.length > 0 ) event.preventDefault();
		} );
		window.addEventListener( "nav" , ( event ) => {
			if ( event.detail.screen === "import" ) this.loadKits();
		} );
	},

	watchDrops( panel ) {
		const carriesFiles = ( event ) => Array.from( event.dataTransfer.types ).includes( "Files" );
		const mark = ( on ) => panel.classList.toggle( "file-drop-active" , on );
		[ "dragenter" , "dragover" ].forEach( ( name ) => panel.addEventListener( name , ( event ) => {
			if ( !carriesFiles( event ) ) return;
			event.preventDefault();
			mark( true );
		} ) );
		panel.addEventListener( "dragleave" , ( event ) => {
			if ( !panel.contains( event.relatedTarget ) ) mark( false );
		} );
		panel.addEventListener( "drop" , ( event ) => {
			if ( !carriesFiles( event ) ) return;
			event.preventDefault();
			mark( false );
			this.readFile( event.dataTransfer.files[ 0 ] );
		} );
	},

	problem( message ) {
		Dom.text( Dom.get( "import-problem" ) , message );
		Dom.show( Dom.get( "import-problem" ) , Boolean( message ) );
	},

	progress( message ) {
		Dom.text( Dom.get( "import-progress" ) , message );
		Dom.show( Dom.get( "import-progress" ) , Boolean( message ) );
	},

	async readFile( file ) {
		if ( !file ) return;
		this.problem( "" );
		try {
			this.accept( await KitImportParse.file( file ) );
		} catch ( error ) {
			this.accept( { rows: [] , quiet: true } );
			// What the parser says is a sentence; anything else is a broken file.
			this.problem( error.constructor === Error ? error.message : I18n.get( "import.unreadable" ) );
		}
		// So the same file can be picked again after a fix.
		Dom.get( "import-file" ).value = "";
	},

	async readText() {
		const text = Dom.get( "import-text" ).value;
		if ( text.trim() === "" ) return;
		this.problem( "" );
		const address = KitImportParse.listAddress( text );
		try {
			if ( address ) await this.readAmazon( address );
			else this.accept( KitImportParse.text( text , false ) );
		} catch ( error ) {
			this.accept( { rows: [] , quiet: true } );
			this.problem( Dom.worded( error ) );
		}
	},

	async readAmazon( address ) {
		const rows = [];
		const seen = new Set();
		const had = new Set();
		let next = address;
		let stopped = "";
		try {
			for ( let page = 1 ; next && page <= this.pagesMax && !seen.has( next ) ; page += 1 ) {
				this.progress( KitUI.say( "import.reading" , { page: page } ) );
				seen.add( next );
				let reply;
				try {
					reply = await Api.post( "/api/import/amazon" , { url: next } );
				} catch ( error ) {
					if ( rows.length === 0 ) throw error;
					stopped = KitUI.say( "import.partial" , { page: page - 1 } );
					break;
				}
				const found = KitImportParse.amazonPage( reply.html , reply.url , true );
				const fresh = found.rows.filter( ( row ) => row.listId === "" || !had.has( row.listId ) );
				fresh.forEach( ( row ) => had.add( row.listId ) );
				rows.push( ...fresh );
				next = fresh.length > 0 ? found.next : "";
				if ( next && page === this.pagesMax ) stopped = KitUI.say( "import.partial" , { page: page } );
			}
		} finally {
			this.progress( "" );
		}
		this.accept( { rows: rows , meaning: "want" , quiet: true } );
		// Amazon answers a list it will not show with an ordinary page.
		if ( rows.length === 0 ) this.problem( I18n.get( "errors.amazon_not_found" ) );
		else if ( stopped ) this.problem( stopped );
	},

	// What was read, ready to check.
	accept( found ) {
		this.found = found;
		Dom.get( "import-search" ).value = "";
		if ( found.meaning ) Dom.get( "import-meaning" ).value = found.meaning;
		if ( found.name ) Dom.get( "import-kit-name" ).value = found.name.slice( 0 , 80 );
		Dom.show( Dom.get( "import-meaning-field" ) , !found.exact );
		Dom.show( Dom.get( "import-columns" ) , Boolean( found.table ) );
		if ( found.table ) this.renderColumns();
		this.setRows( found.table ? this.mapped() : found.rows );
		if ( this.rows.length === 0 && !found.table ) {
			if ( !found.quiet ) this.problem( I18n.get( "import.nothing_found" ) );
			return;
		}
		Dom.reveal( Dom.get( "import-review" ) , "start" );
	},

	setRows( rows ) {
		this.rows = rows.map( ( row ) => ( { ...row , name: row.name.slice( 0 , 160 ) } ) );
		this.markDuplicates();
		this.renderRows();
		Dom.show( Dom.get( "import-review" ) , this.rows.length > 0 || Boolean( this.found.table ) );
	},

	/* Which column is which */

	renderColumns() {
		const { table , columns } = this.found;
		Dom.swap( Dom.get( "import-column-fields" ) , ...KitImportParse.fields.map( ( field ) => {
			const id = "import-column-" + field;
			const select = Dom.el( "select" , { class: "form-select form-select-sm" , attrs: { id: id } , children: [
				Dom.el( "option" , { text: I18n.get( "import.column_none" ) , attrs: { value: "" } } ),
				...table.titles.map( ( title , index ) => Dom.el( "option" , { text: title , attrs: { value: String( index ) } } ) ),
			] } );
			select.value = columns[ field ] === undefined ? "" : String( columns[ field ] );
			select.addEventListener( "change" , () => {
				if ( select.value === "" ) delete columns[ field ];
				else columns[ field ] = Number( select.value );
				this.remap();
			} );
			return Dom.el( "div" , { class: "col" , children: [
				Dom.el( "label" , { class: "form-label small" , text: I18n.get( "import.field_" + field ) , attrs: { for: id } } ),
				select,
			] } );
		} ) );
	},

	mapped() {
		const { table , columns } = this.found;
		const guess = KitImportParse.dateOrder( table , columns );
		// Asked only when a date could be read two ways; a new answer to a question
		// already on screen stands.
		const box = Dom.get( "import-order-field" );
		const order = guess.asks && !box.hidden ? Dom.get( "import-order" ).value : guess.order;
		Dom.get( "import-order" ).value = order;
		Dom.show( box , guess.asks );
		return KitImportParse.tableRows( table , columns , order );
	},

	remap() {
		if ( this.found && this.found.table ) this.setRows( this.mapped() );
	},

	/* The kit it goes to */

	async loadKits() {
		const select = Dom.get( "import-kit" );
		const chosen = select.value;
		try {
			this.kits = ( await KitUI.all( "/api/kits" , "kits" , {} ) ).filter( ( kit ) => kit.access !== "view" );
		} catch ( error ) {
			App.showError( Dom.worded( error ) );
			return;
		}
		Dom.swap( select , Dom.el( "option" , { text: I18n.get( "import.kit_new" ) , attrs: { value: "" } } ),
			...this.kits.map( ( kit ) => Dom.el( "option" , { text: kit.name , attrs: { value: kit.id } } ) ) );
		if ( this.kits.some( ( kit ) => kit.id === chosen ) ) select.value = chosen;
		const name = Dom.get( "import-kit-name" );
		if ( name.value === "" ) name.value = I18n.get( "import.kit_name_default" );
		await this.pickKit();
	},

	async pickKit() {
		const id = Dom.get( "import-kit" ).value;
		Dom.show( Dom.get( "import-kit-name-field" ) , id === "" );
		let names = [];
		try {
			if ( id !== "" ) names = ( await Api.request( "/api/kits/" + id ) ).items.map( ( item ) => item.name.trim().toLowerCase() );
		} catch ( error ) {
			App.showError( Dom.worded( error ) );
		}
		if ( id !== Dom.get( "import-kit" ).value ) return;
		this.existing = new Set( names );
		this.markDuplicates();
		this.renderRows();
	},

	// One the kit has already starts unticked, unless its box was touched.
	markDuplicates() {
		this.rows.forEach( ( row ) => {
			row.duplicate = this.existing.has( row.name.trim().toLowerCase() );
			if ( !row.touched ) row.ticked = !row.duplicate;
		} );
	},

	/* The rows */

	shown() {
		const words = Dom.get( "import-search" ).value.trim().toLowerCase();
		return words === "" ? this.rows : this.rows.filter( ( row ) => row.name.toLowerCase().includes( words ) );
	},

	tickAll( on ) {
		this.shown().forEach( ( row ) => {
			row.ticked = on;
			row.touched = true;
		} );
		this.renderRows();
	},

	renderRows() {
		const rows = this.shown();
		const body = Dom.get( "import-table" ).querySelector( "tbody" );
		Dom.swap( body , ...rows.slice( 0 , this.shownMax ).map( ( row ) => this.row( row ) ) );
		if ( rows.length === 0 ) Pager.empty( Dom.get( "import-table" ) );
		Pager.label( "import-table" );
		const more = rows.length > this.shownMax ? KitUI.say( "import.too_many" , { shown: this.shownMax } ) : "";
		Dom.text( Dom.get( "import-more" ) , more );
		Dom.show( Dom.get( "import-more" ) , more !== "" );
		Dom.show( Dom.get( "import-no-dates" ) , this.rows.length > 0 && !this.rows.some( ( row ) => row.expires || row.never ) );
		this.renderCount();
	},

	renderCount() {
		Dom.text( Dom.get( "import-count" ) , KitUI.say( "import.count" , { count: this.rows.filter( ( row ) => row.ticked ).length , total: this.rows.length } ) );
	},

	row( row ) {
		const field = ( type , value , label , attrs , change ) => {
			const input = Dom.el( "input" , { class: "form-control form-control-sm" , attrs: { type: type , "aria-label": label + " (" + row.name + ")" , ...attrs } } );
			input.value = value === null ? "" : value;
			input.addEventListener( "change" , () => { if ( input.checkValidity() ) change( input.value ); } );
			return input;
		};
		const tick = Dom.el( "input" , { class: "form-check-input" , attrs: { type: "checkbox" , "aria-label": KitUI.say( "import.tick_label" , { name: row.name } ) } } );
		tick.checked = row.ticked;
		tick.addEventListener( "change" , () => {
			row.ticked = tick.checked;
			row.touched = true;
			this.renderCount();
		} );
		const notes = [ row.duplicate ? I18n.get( "import.duplicate" ) : "" , row.badDate ? KitUI.say( "import.bad_date" , { value: row.badDate } ) : "" , row.notes ].filter( Boolean );
		return Dom.el( "tr" , { children: [
			KitUI.cell( [ tick ] ),
			KitUI.cell( [ field( "text" , row.name , I18n.get( "import.table_name" ) , { maxlength: "160" } , ( value ) => { row.name = value.trim(); } ) ] , "import-name" ),
			KitUI.cell( [ field( "number" , row.qty , I18n.get( "import.table_qty" ) , { min: "0" , max: "100000" , step: "any" } , ( value ) => { row.qty = Number( value ); } ) ] , "import-qty" ),
			KitUI.cell( [ row.never
				? Dom.el( "span" , { class: "text-body-secondary" , text: I18n.get( "items.no_date_needed" ) } )
				: field( "date" , row.expires , I18n.get( "import.table_expires" ) , { min: "1990-01-01" , max: "2200-12-31" } , ( value ) => { row.expires = value || null; } ) ] ),
			KitUI.cell( notes.map( ( note ) => KitUI.small( note ) ) , "text-break" ),
		] } );
	},

	/* Saving */

	// Rows naming the same thing are one item, with a lot for each.
	items() {
		const want = Dom.get( "import-meaning" ).value === "want" && !this.found.exact;
		const merged = new Map();
		this.rows.filter( ( row ) => row.ticked && row.name.trim() !== "" ).forEach( ( row ) => {
			const key = row.name.trim().toLowerCase() + "\n" + row.unit.toLowerCase();
			if ( !merged.has( key ) ) merged.set( key , { rows: [] , item: { ...row.more , name: row.name.trim() , never_expires: row.never , lots: [] } } );
			const { rows , item } = merged.get( key );
			rows.push( row );
			[ [ "category" , 60 ] , [ "unit" , 30 ] , [ "notes" , 1000 ] , [ "url" , 2000 ] , [ "asin" , 20 ] ].forEach( ( [ name , most ] ) => {
				if ( !item[ name ] ) item[ name ] = row[ name ].slice( 0 , most );
			} );
			if ( item.price == null ) item.price = row.price;
			if ( !want && row.qty > 0 ) item.lots.push( { qty: row.qty , expires_on: row.never ? null : row.expires } );
		} );
		return Array.from( merged.values() , ( { rows , item } ) => {
			const targets = rows.filter( ( row ) => row.target !== null ).map( ( row ) => row.target );
			const total = rows.reduce( ( sum , row ) => sum + row.qty , 0 );
			return { ...item , target_qty: Math.min( targets.length > 0 ? Math.max( ...targets ) : total , 100000 ) };
		} );
	},

	// All of it or none: a part that is refused takes the parts before it back.
	async send( kitId , items ) {
		let batch = "";
		let added = 0;
		try {
			for ( let start = 0 ; start < items.length ; start += this.batch ) {
				const reply = await Api.post( "/api/kits/" + kitId + "/import" , { items: items.slice( start , start + this.batch ) , batch_id: batch } );
				batch = reply.batch_id;
				added += reply.added;
			}
		} catch ( error ) {
			if ( batch ) await Api.post( "/api/kits/" + kitId + "/import/" + batch + "/undo" ).catch( () => {} );
			throw error;
		}
		return { batch: batch , added: added };
	},

	async save() {
		const items = this.items();
		const picked = Dom.get( "import-kit" ).value;
		const name = Dom.get( "import-kit-name" ).value.trim();
		this.problem( "" );
		const refuse = ( message ) => {
			this.problem( message );
			Dom.reveal( Dom.get( "import-problem" ) );
		};
		if ( items.length === 0 ) return refuse( I18n.get( "import.nothing_ticked" ) );
		if ( picked === "" && name === "" ) return refuse( I18n.get( "import.new_kit_needs_name" ) );
		let kitId = picked;
		let sent;
		try {
			if ( picked === "" ) kitId = ( await Api.post( "/api/kits" , { name: name } ) ).id;
			sent = await this.send( kitId , items );
		} catch ( error ) {
			if ( picked === "" && kitId !== "" ) await Api.post( "/api/kits/" + kitId + "/delete" ).catch( () => {} );
			return refuse( Dom.worded( error ) );
		}
		// A new kit goes and comes back whole.
		const undo = picked === ""
			? async () => { await Api.post( "/api/kits/" + kitId + "/delete" ); Nav.go( "/kits" ); }
			: async () => { await Api.post( "/api/kits/" + kitId + "/import/" + sent.batch + "/undo" ); await Kit.refresh(); };
		const redo = picked === ""
			? async () => { await Api.post( "/api/kits/" + kitId + "/restore" ); Nav.go( "/kits/" + kitId ); }
			: async () => { sent = await this.send( kitId , items ); await Kit.refresh(); };
		this.clear();
		Nav.go( "/kits/" + kitId );
		Undo.record( { label: I18n.get( "undo.items_imported" ) , toast: true , screen: picked === "" ? null : undefined , undo: undo , redo: redo } );
		return undefined;
	},

	clear() {
		this.found = null;
		this.rows = [];
		Dom.get( "import-text" ).value = "";
		Dom.get( "import-kit-name" ).value = "";
		Dom.show( Dom.get( "import-review" ) , false );
	},
};
