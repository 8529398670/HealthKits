// The Dashboard: how many things need doing across all kits, and which.
const Dashboard = {
	// Which tile's items are listed; attention is all of them.
	showing: "attention",
	tiles: [
		{ show: "expired" , count: "expired" , key: "tile_expired" , tone: "danger" },
		{ show: "expiring" , count: "expiring" , key: "tile_expiring" , tone: "warning" },
		{ show: "reorder" , count: "to_buy" , key: "tile_to_buy" , tone: "warning" },
		{ show: "date_missing" , count: "date_missing" , key: "tile_date_missing" , tone: "secondary" },
		{ show: "on_order" , count: "on_order" , key: "tile_on_order" , tone: "secondary" },
	],

	init() {
		Dom.show( Dom.get( "dashboard-panel" ) , true );
		// Built once and updated in place, so a press never loses its button.
		Dom.swap( Dom.get( "dashboard-tiles" ) , ...this.tiles.map( ( tile ) => {
			tile.number = Dom.el( "span" , { class: "kit-tile-number" , text: "0" } );
			tile.button = Dom.el( "button" , {
				class: "card kit-tile app-lift w-100 h-100",
				attrs: { type: "button" , "aria-pressed": "false" },
				children: [ tile.number , Dom.el( "span" , { class: "small" , text: I18n.get( "dashboard." + tile.key ) } ) ],
				on: { click: () => this.show( this.showing === tile.show ? "attention" : tile.show ) },
			} );
			return Dom.el( "div" , { class: "col" , children: [ tile.button ] } );
		} ) );
		Dom.onPress( Dom.get( "dashboard-all" ) , () => this.show( "attention" ) );
		KitUI.watch( "dashboard" , "dashboard-panel" , () => this.refresh() );
	},

	show( which ) {
		this.showing = which;
		return this.refresh();
	},

	renderRow( item ) {
		const refresh = () => this.refresh();
		Dom.get( "dashboard-table" ).querySelector( "tbody" ).appendChild( Dom.el( "tr" , { attrs: { "data-key": item.id } , children: [
			KitUI.nameCell( item , true ),
			KitUI.cell( [ KitUI.status( item ) ] ),
			KitUI.stockCell( item ),
			KitUI.dateCell( item , refresh ),
			KitUI.actionsCell( item , refresh ),
		] } ) );
	},

	async refresh() {
		KitUI.started = performance.now();
		let overview;
		try {
			overview = await Api.request( "/api/overview" );
		} catch ( error ) {
			App.showError( Dom.worded( error ) );
			return;
		}
		this.tiles.forEach( ( tile ) => {
			const count = overview.summary[ tile.count ];
			Dom.text( tile.number , KitUI.number( count ) );
			tile.number.className = "kit-tile-number" + ( count > 0 && tile.tone !== "secondary" ? " text-" + tile.tone + "-emphasis" : "" );
			tile.button.setAttribute( "aria-pressed" , String( this.showing === tile.show ) );
		} );
		const none = overview.kits === 0;
		Dom.show( Dom.get( "dashboard-start" ) , none );
		Dom.show( Dom.get( "dashboard-tiles" ) , !none );
		Dom.show( Dom.get( "dashboard-list" ) , !none );
		Dom.text( Dom.get( "dashboard-heading" ) , I18n.get( this.showing === "attention" ? "dashboard.list_heading" : "dashboard.heading_" + this.showing ) );
		Dom.show( Dom.get( "dashboard-all" ) , this.showing !== "attention" );
		if ( !none ) await KitUI.load( "dashboard-table" , { show: this.showing } , this.renderRow.bind( this ) );
	},
};
