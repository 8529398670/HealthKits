// The Import screen: read a list, check every row, save the ones kept. Nothing
// reaches the server before Save, but a store link's address, which the
// server has to fetch because a browser may not, and the items' names, which it
// sorts into kits. Parsing: kit_import_parse.js.
//
// A row's place is where it goes when the list is sorted: "kit:<id>", or
// "new:<key>" for a kit in fresh, which has the name each new one will get.
const Import = {
	// Pages of one store list, and rows drawn at once.
	pagesMax: 20,
	shownMax: 200,
	batch: 200,
	found: null,
	rows: [],
	kits: [],
	existing: new Set(),
	sortMax: 1000,
	fresh: new Map(),
	placeCounts: new Map(),
	sortRun: 0,
	// Whether the kit was picked by hand.
	kitTouched: false,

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
		Dom.get( "import-kit" ).addEventListener( "input" , () => { this.kitTouched = true; } );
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
			if ( address ) await this.readStore( address );
			else this.accept( KitImportParse.text( text , false ) );
		} catch ( error ) {
			this.accept( { rows: [] , quiet: true } );
			this.problem( Dom.worded( error ) );
		}
	},

	async readStore( address ) {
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
					reply = await Api.post( "/api/import/page" , { url: next } );
				} catch ( error ) {
					if ( rows.length === 0 ) throw error;
					stopped = KitUI.say( "import.partial" , { page: page - 1 } );
					break;
				}
				const found = KitImportParse.storePage( reply.html , reply.url , true );
				const fresh = found.rows.filter( ( row ) => row.listId === "" || !had.has( row.listId ) );
				fresh.forEach( ( row ) => had.add( row.listId ) );
				rows.push( ...fresh );
				next = fresh.length > 0 ? found.next : "";
				if ( found.total > rows.length ) stopped = KitUI.say( "import.partial_count" , { count: rows.length , total: found.total } );
				if ( next && page === this.pagesMax ) stopped = KitUI.say( "import.partial" , { page: page } );
			}
		} finally {
			this.progress( "" );
		}
		this.accept( { rows: rows , meaning: "want" , quiet: true } );
		// A store answers a list it will not show with an ordinary page.
		if ( rows.length === 0 ) this.problem( I18n.get( "errors.store_not_found" ) );
		else if ( stopped ) this.problem( stopped );
	},

	// What was read, ready to check.
	accept( found ) {
		this.found = found;
		Dom.get( "import-search" ).value = "";
		if ( found.meaning ) Dom.get( "import-meaning" ).value = found.meaning;
		if ( found.name ) {
			Dom.get( "import-kit-name" ).value = found.name.slice( 0 , 80 );
			// A kit exported from here is one kit already.
			if ( !this.kitTouched ) {
				Dom.get( "import-kit" ).value = "";
				this.pickKit();
			}
		}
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
		this.fresh = new Map();
		this.markDuplicates();
		this.renderPlaces();
		this.renderRows();
		this.sortRows();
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
		const hadOptions = select.options.length > 0;
		try {
			this.kits = ( await KitUI.all( "/api/kits" , "kits" , {} ) ).filter( ( kit ) => kit.access !== "view" );
		} catch ( error ) {
			App.showError( Dom.worded( error ) );
			return;
		}
		Dom.swap( select , Dom.el( "option" , { text: I18n.get( "import.kit_auto" ) , attrs: { value: "auto" } } ),
			Dom.el( "option" , { text: I18n.get( "import.kit_new" ) , attrs: { value: "" } } ),
			...this.kits.map( ( kit ) => Dom.el( "option" , { text: kit.name , attrs: { value: kit.id } } ) ) );
		// Before the first read the select is empty, which is not a choice.
		select.value = hadOptions && ( chosen === "" || this.kits.some( ( kit ) => kit.id === chosen ) ) ? chosen : "auto";
		const name = Dom.get( "import-kit-name" );
		if ( name.value === "" ) name.value = I18n.get( "import.kit_name_default" );
		await this.pickKit();
	},

	async pickKit() {
		const id = Dom.get( "import-kit" ).value;
		Dom.show( Dom.get( "import-kit-name-field" ) , id === "" );
		let names = [];
		try {
			if ( id !== "" && id !== "auto" ) names = ( await Api.request( "/api/kits/" + id ) ).items.map( ( item ) => item.name.trim().toLowerCase() );
		} catch ( error ) {
			App.showError( Dom.worded( error ) );
		}
		if ( id !== Dom.get( "import-kit" ).value ) return;
		this.existing = new Set( names );
		this.markDuplicates();
		this.renderPlaces();
		this.renderRows();
		await this.sortRows();
	},

	/* Sorting them into kits */

	sorted() {
		return Dom.get( "import-kit" ).value === "auto";
	},

	// The kit a place is, or undefined for a new one or one that is gone.
	placeKit( place ) {
		return this.kits.find( ( kit ) => "kit:" + kit.id === place );
	},

	unplaced() {
		return this.rows.filter( ( row ) => row.name.trim() !== "" && !this.placeKit( row.place ) && !this.fresh.has( row.place ) );
	},

	// Asks where each row goes that has no place yet.
	async sortRows() {
		const run = this.sortRun += 1;
		const left = this.sorted() ? this.unplaced() : [];
		if ( left.length === 0 ) return;
		this.progress( I18n.get( "import.sorting" ) );
		const answers = [];
		try {
			for ( let start = 0 ; start < left.length ; start += this.sortMax ) {
				const items = left.slice( start , start + this.sortMax ).map( ( row ) => ( { name: row.name.trim() , category: row.category.slice( 0 , 60 ) , asin: row.asin.slice( 0 , 20 ) } ) );
				answers.push( ...( await Api.post( "/api/import/sort" , { items: items } ) ).items );
				if ( run !== this.sortRun ) return;
			}
		} catch ( error ) {
			if ( run === this.sortRun ) this.problem( Dom.worded( error ) );
			return;
		} finally {
			if ( run === this.sortRun ) this.progress( "" );
		}
		left.forEach( ( row , index ) => {
			const answer = answers[ index ];
			row.place = answer.kit_id ? "kit:" + answer.kit_id : "new:" + answer.new_kit;
			row.answer = { ...answer , place: row.place };
			if ( !answer.kit_id && !this.fresh.has( row.place ) ) this.fresh.set( row.place , answer.new_kit );
			// A kit made since this screen read them.
			if ( answer.kit_id && !this.placeKit( row.place ) ) this.kits.push( { id: answer.kit_id , name: answer.kit_name } );
		} );
		this.markDuplicates();
		this.renderPlaces();
		this.renderRows();
	},

	placeName( place ) {
		const kit = this.placeKit( place );
		return kit ? kit.name : this.fresh.get( place ) || I18n.get( "import.place_new" );
	},

	// Every kit in use, with how many go there; a new one's name can be changed.
	renderPlaces() {
		const places = this.sorted() ? Array.from( new Set( this.rows.map( ( row ) => row.place ).filter( Boolean ) ) ) : [];
		places.sort( ( a , b ) => Number( this.fresh.has( a ) ) - Number( this.fresh.has( b ) ) || this.placeName( a ).localeCompare( this.placeName( b ) ) );
		this.placeCounts = new Map();
		Dom.swap( Dom.get( "import-place-list" ) , ...places.map( ( place ) => {
			const count = Dom.el( "span" , { class: "small text-body-secondary" } );
			this.placeCounts.set( place , count );
			if ( !this.fresh.has( place ) ) return Dom.el( "li" , { class: "d-flex flex-wrap align-items-center gap-2" , children: [ Dom.el( "span" , { class: "text-break" , text: this.placeName( place ) } ) , count ] } );
			const input = Dom.el( "input" , { class: "form-control form-control-sm w-auto" , attrs: { type: "text" , maxlength: "80" , "aria-label": KitUI.say( "import.place_name_label" , { name: this.placeName( place ) } ) } } );
			input.value = this.fresh.get( place );
			input.addEventListener( "change" , () => {
				this.fresh.set( place , input.value.trim() );
				this.renderRows();
			} );
			return Dom.el( "li" , { class: "d-flex flex-wrap align-items-center gap-2" , children: [ Dom.badge( I18n.get( "import.place_new" ) , "info" ) , input , count ] } );
		} ) );
		Dom.show( Dom.get( "import-places" ) , places.length > 0 );
	},

	placeSelect( row ) {
		const option = ( value , text ) => Dom.el( "option" , { text: text , attrs: { value: value } } );
		const group = ( key , options ) => options.length > 0 ? Dom.el( "optgroup" , { attrs: { label: I18n.get( key ) } , children: options } ) : null;
		const select = Dom.el( "select" , {
			class: "form-select form-select-sm",
			attrs: { "aria-label": KitUI.say( "import.place_label" , { name: row.name } ) },
			children: [
				group( "import.places_yours" , this.kits.map( ( kit ) => option( "kit:" + kit.id , kit.name ) ) ),
				group( "import.places_new" , Array.from( this.fresh.keys() , ( place ) => option( place , this.placeName( place ) ) ).concat( option( "another" , I18n.get( "import.place_another" ) ) ) ),
			].filter( Boolean ),
		} );
		select.value = row.place || "";
		select.addEventListener( "change" , () => {
			row.place = select.value;
			if ( row.place === "another" ) {
				let number = 1;
				while ( this.fresh.has( "new:#" + number ) ) number += 1;
				row.place = "new:#" + number;
				this.fresh.set( row.place , I18n.get( "import.place_new" ) + " " + number );
			}
			this.markDuplicates();
			this.renderPlaces();
			this.renderRows();
		} );
		return select;
	},

	// Why it was put there, while it still is.
	placeNote( row ) {
		const { answer } = row;
		if ( !answer || answer.place !== row.place ) return "";
		if ( answer.reason === "no_match" ) return I18n.get( "import.sorted_none" );
		return [ answer.like ? KitUI.say( "import.sorted_like" , { item: answer.like } ) : "" , answer.sure ? "" : I18n.get( "import.sorted_unsure" ) ].filter( Boolean ).join( ". " );
	},

	// One the kit has already starts unticked, unless its box was touched.
	markDuplicates() {
		this.rows.forEach( ( row ) => {
			row.duplicate = this.sorted()
				? Boolean( row.answer && row.answer.in_kits.some( ( id ) => "kit:" + id === row.place ) )
				: this.existing.has( row.name.trim().toLowerCase() );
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
		Dom.show( Dom.get( "import-place-head" ) , this.sorted() );
		Dom.text( Dom.get( "import-save" ) , I18n.get( this.sorted() ? "import.save_sorted_button" : "import.save_button" ) );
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
		this.placeCounts.forEach( ( count , place ) => Dom.text( count , KitUI.say( "import.place_count" , { count: this.rows.filter( ( row ) => row.ticked && row.place === place ).length } ) ) );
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
		const already = row.duplicate ? I18n.get( "import.duplicate" ) : "";
		const notes = [ this.sorted() ? "" : already , row.badDate ? KitUI.say( "import.bad_date" , { value: row.badDate } ) : "" , row.notes ].filter( Boolean );
		return Dom.el( "tr" , { children: [
			KitUI.cell( [ tick ] ),
			KitUI.cell( [ KitUI.withPicture( row , [ field( "text" , row.name , I18n.get( "import.table_name" ) , { maxlength: "160" } , ( value ) => { row.name = value.trim(); } ) ] ) ] , "import-name" ),
			KitUI.cell( [ field( "number" , row.qty , I18n.get( "import.table_qty" ) , { min: "0" , max: "100000" , step: "any" } , ( value ) => { row.qty = Number( value ); } ) ] , "import-qty" ),
			KitUI.cell( [ row.never
				? Dom.el( "span" , { class: "text-body-secondary" , text: I18n.get( "items.no_date_needed" ) } )
				: field( "date" , row.expires , I18n.get( "import.table_expires" ) , { min: "1990-01-01" , max: "2200-12-31" } , ( value ) => { row.expires = value || null; } ) ] ),
			this.sorted() ? KitUI.cell( [ this.placeSelect( row ) , KitUI.small( already || this.placeNote( row ) ) ] , "import-place" ) : null,
			KitUI.cell( notes.map( ( note ) => KitUI.small( note ) ) , "text-break" ),
		].filter( Boolean ) } );
	},

	/* Saving */

	// Rows naming the same thing are one item, with a lot for each.
	items( from ) {
		const want = Dom.get( "import-meaning" ).value === "want" && !this.found.exact;
		const merged = new Map();
		from.forEach( ( row ) => {
			const key = row.name.trim().toLowerCase() + "\n" + row.unit.toLowerCase();
			if ( !merged.has( key ) ) merged.set( key , { rows: [] , item: { ...row.more , name: row.name.trim() , never_expires: row.never , lots: [] } } );
			const { rows , item } = merged.get( key );
			rows.push( row );
			[ [ "category" , 60 ] , [ "unit" , 30 ] , [ "notes" , 1000 ] , [ "url" , 2000 ] , [ "asin" , 20 ] , [ "image" , 80 ] ].forEach( ( [ name , most ] ) => {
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

	// Where the ticked rows go: [ { id , name , items } ], id "" for a kit to
	// make. New kits given one name are one kit.
	parts() {
		const ticked = this.rows.filter( ( row ) => row.ticked && row.name.trim() !== "" );
		const picked = Dom.get( "import-kit" ).value;
		if ( ticked.length === 0 ) return [];
		if ( !this.sorted() ) return [ { id: picked , name: Dom.get( "import-kit-name" ).value.trim() , items: this.items( ticked ) } ];
		const groups = new Map();
		ticked.forEach( ( row ) => {
			const kit = this.placeKit( row.place );
			const name = kit ? kit.name : this.fresh.get( row.place ).trim();
			const key = kit ? row.place : "new:" + name.toLowerCase();
			if ( !groups.has( key ) ) groups.set( key , { id: kit ? kit.id : "" , name: name , rows: [] } );
			groups.get( key ).rows.push( row );
		} );
		return Array.from( groups.values() , ( { id , name , rows } ) => ( { id: id , name: name , items: this.items( rows ) } ) );
	},

	// Takes back what was saved to each kit: a new one goes whole.
	async takeBack( saved ) {
		for ( const part of saved ) {
			await Api.post( "/api/kits/" + part.id + ( part.made ? "/delete" : "/import/" + part.batch + "/undo" ) );
		}
	},

	// Every kit or none: one that is refused takes the ones before it back.
	async saveParts( parts ) {
		const saved = [];
		try {
			for ( const part of parts ) {
				const made = part.id === "";
				const id = made ? ( await Api.post( "/api/kits" , { name: part.name } ) ).id : part.id;
				if ( made ) saved.push( { id: id , made: true } );
				const sent = await this.send( id , part.items );
				if ( !made ) saved.push( { id: id , made: false , batch: sent.batch , items: part.items } );
			}
		} catch ( error ) {
			for ( const part of saved ) await this.takeBack( [ part ] ).catch( () => {} );
			throw error;
		}
		return saved;
	},

	async putBack( saved ) {
		for ( const part of saved ) {
			if ( part.made ) await Api.post( "/api/kits/" + part.id + "/restore" );
			else part.batch = ( await this.send( part.id , part.items ) ).batch;
		}
	},

	async save() {
		this.problem( "" );
		const refuse = ( message ) => {
			this.problem( message );
			Dom.reveal( Dom.get( "import-problem" ) );
		};
		if ( this.sorted() && this.unplaced().some( ( row ) => row.ticked ) ) {
			this.sortRows();
			return refuse( I18n.get( "import.still_sorting" ) );
		}
		const parts = this.parts();
		if ( parts.length === 0 ) return refuse( I18n.get( "import.nothing_ticked" ) );
		if ( parts.some( ( part ) => part.id === "" && part.name === "" ) ) return refuse( I18n.get( "import.new_kit_needs_name" ) );
		let saved;
		try {
			saved = await this.saveParts( parts );
		} catch ( error ) {
			return refuse( Dom.worded( error ) );
		}
		// One kit is shown; after several, the list of them.
		const there = saved.length === 1 ? "/kits/" + saved[ 0 ].id : "/kits";
		const stays = saved.length === 1 && !saved[ 0 ].made;
		this.clear();
		Nav.go( there );
		Undo.record( {
			label: I18n.get( "undo.items_imported" ),
			toast: true,
			screen: stays ? undefined : null,
			undo: async () => {
				await this.takeBack( saved );
				if ( stays ) await Kit.refresh();
				else Nav.go( "/kits" );
			},
			redo: async () => {
				await this.putBack( saved );
				if ( stays ) await Kit.refresh();
				else Nav.go( there );
			},
		} );
		return undefined;
	},

	clear() {
		this.found = null;
		this.rows = [];
		this.fresh = new Map();
		this.kitTouched = false;
		Dom.get( "import-kit" ).value = "auto";
		Dom.get( "import-text" ).value = "";
		Dom.get( "import-kit-name" ).value = "";
		Dom.show( Dom.get( "import-review" ) , false );
	},
};
