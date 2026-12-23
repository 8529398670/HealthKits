// The Kits screen: a card for each kit, and the starter kits to make one from.
const Kits = {
	templates: null,

	init() {
		Dom.show( Dom.get( "kits-panel" ) , true );
		Dom.typed( Dom.get( "kits-search" ) , () => this.refresh() );
		Dom.onPress( Dom.get( "kits-new" ) , () => this.create( null ) );
		KitUI.watch( "kits" , "kits-panel" , () => this.refresh() );
	},

	fields( kit ) {
		return [
			{ name: "name" , label: I18n.get( "kits.field_name" ) , value: kit.name , required: true , maxLength: 80 },
			{ name: "situation" , label: I18n.get( "kits.field_situation" ) , value: kit.situation , maxLength: 60 , help: I18n.get( "kits.field_situation_help" ) },
			{ name: "location" , label: I18n.get( "kits.field_location" ) , value: kit.location , maxLength: 120 },
			{ name: "notes" , label: I18n.get( "kits.field_notes" ) , value: kit.notes , type: "textarea" , maxLength: 2000 },
		];
	},

	// Makes one and opens it.
	async create( template ) {
		let made = null;
		await Dom.form( {
			title: I18n.get( "kits.new_heading" ),
			submit: I18n.get( "kits.create_button" ),
			fields: this.fields( template ? { name: template.name , situation: template.situation } : {} ),
			save: async ( values ) => {
				made = await Api.post( "/api/kits" , { ...values , template_id: template ? template.id : "" } );
			},
		} );
		if ( !made ) return;
		this.recordMade( made.id );
		Nav.go( "/kits/" + made.id );
	},

	// The kit's own page is gone once it is undone, so undoing shows the list.
	recordMade( id ) {
		const set = async ( there ) => {
			await Api.post( "/api/kits/" + id + ( there ? "/restore" : "/delete" ) );
			Nav.go( there ? "/kits/" + id : "/kits" );
		};
		Undo.record( { label: I18n.get( "undo.kit_created" ) , toast: true , screen: null , undo: () => set( false ) , redo: () => set( true ) } );
	},

	badges( summary ) {
		if ( summary.items === 0 ) return [ Dom.badge( I18n.get( "kits.badge_empty" ) , "secondary" ) ];
		const found = [ [ "expired" , "danger" ] , [ "expiring" , "warning" ] , [ "to_buy" , "warning" ] , [ "date_missing" , "secondary" ] ]
			.filter( ( [ name ] ) => summary[ name ] > 0 )
			.map( ( [ name , tone ] ) => Dom.badge( KitUI.say( "kits.badge_" + name , { count: summary[ name ] } ) , tone ) );
		return found.length > 0 ? found : [ Dom.badge( I18n.get( "kits.badge_ok" ) , "success" ) ];
	},

	checked( kit ) {
		return kit.last_checked_on ? KitUI.say( "kits.checked" , { when: KitUI.day( kit.last_checked_on ) } ) : I18n.get( "kits.never_checked" );
	},

	card( kit ) {
		const lines = [
			[ kit.situation , kit.location ].filter( Boolean ).join( ", " ),
			KitUI.say( "kits.items" , { count: kit.summary.items } ),
			this.checked( kit ),
			kit.access === "owner" ? "" : KitUI.say( "kits.shared_by" , { name: kit.owner_name } ),
		].filter( Boolean );
		return Dom.el( "div" , { class: "col" , attrs: { "data-key": kit.id } , children: [
			Dom.el( "a" , { class: "card app-lift h-100 text-decoration-none text-reset" , attrs: { href: "/kits/" + kit.id } , children: [
				Dom.el( "div" , { class: "card-body vstack gap-2" , children: [
					Dom.el( "div" , { class: "fw-semibold fs-5 text-break" , text: kit.name } ),
					Dom.el( "div" , { class: "small text-body-secondary vstack" , children: lines.map( ( line ) => Dom.el( "span" , { class: "text-break" , text: line } ) ) } ),
					Dom.el( "div" , { class: "d-flex flex-wrap gap-1 mt-auto" , children: this.badges( kit.summary ).concat(
						kit.access === "view" ? [ Dom.badge( I18n.get( "kits.view_only" ) , "secondary" ) ] : [] ) } ),
				] } ),
			] } ),
		] } );
	},

	template( template ) {
		const sources = Dom.el( "p" , { class: "small text-body-secondary mb-0" , children: [ Dom.el( "span" , { text: I18n.get( "kits.template_sources" ) } ) ] } );
		template.sources.forEach( ( source , index ) => {
			sources.append( index ? ", " : " " , Dom.el( "a" , { text: source.name , attrs: { href: source.url , target: "_blank" , rel: "noopener noreferrer" } } ) );
		} );
		const items = Dom.el( "details" , { children: [
			Dom.el( "summary" , { text: KitUI.say( "kits.template_items" , { count: template.items.length } ) } ),
			Dom.el( "ul" , { class: "small mt-2 mb-0 ps-3" , children: template.items.map( ( item ) => Dom.el( "li" , { text: item.name + ": " + KitUI.amount( item.qty , item.unit ) } ) ) } ),
		] } );
		return Dom.el( "div" , { class: "col" , children: [ Dom.el( "div" , { class: "app-nested h-100 vstack gap-2" , children: [
			Dom.el( "div" , { class: "fw-semibold" , children: [
				Dom.el( "i" , { class: "bi bi-" + template.icon + " me-2" , attrs: { "aria-hidden": "true" } } ),
				Dom.el( "span" , { text: template.name } ),
			] } ),
			Dom.el( "p" , { class: "small mb-0" , text: template.description } ),
			items,
			sources,
			Dom.el( "button" , {
				class: "btn btn-sm btn-outline-primary align-self-start mt-auto",
				attrs: { type: "button" , "data-write": "" , "aria-label": I18n.get( "kits.template_button" ) + ": " + template.name },
				text: I18n.get( "kits.template_button" ),
				on: { click: () => this.create( template ) },
			} ),
		] } ) ] } );
	},

	// They come with the code, so once is enough.
	async showTemplates() {
		if ( this.templates || KitUI.viewOnly() ) return;
		this.templates = ( await Api.request( "/api/kit-templates" ) ).templates;
		const groups = Array.from( new Set( this.templates.map( ( each ) => each.group ) ) );
		Dom.swap( Dom.get( "kits-templates" ) , ...groups.map( ( group ) => Dom.el( "div" , { children: [
			Dom.el( "h4" , { class: "h6" , text: group } ),
			Dom.el( "div" , { class: "row row-cols-1 row-cols-md-2 row-cols-xl-3 g-3" , children: this.templates.filter( ( each ) => each.group === group ).map( ( each ) => this.template( each ) ) } ),
		] } ) ) );
	},

	async refresh() {
		KitUI.started = performance.now();
		const turn = this.turn = ( this.turn || 0 ) + 1;
		const words = Dom.get( "kits-search" ).value.trim();
		try {
			const [ kits ] = await Promise.all( [ KitUI.all( "/api/kits" , "kits" , { q: words } ) , this.showTemplates() ] );
			if ( turn !== this.turn ) return;
			Dom.swap( Dom.get( "kits-cards" ) , ...kits.map( ( kit ) => this.card( kit ) ) );
			Dom.text( Dom.get( "kits-empty" ) , I18n.get( words ? "kits.no_matches" : "kits.empty" ) );
			Dom.show( Dom.get( "kits-empty" ) , kits.length === 0 );
			Dom.show( Dom.get( "kits-search-field" ) , words !== "" || kits.length > 5 );
		} catch ( error ) {
			App.showError( Dom.worded( error ) );
		}
	},
};
