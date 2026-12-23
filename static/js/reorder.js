// The Reorder screen: what to buy across every kit, and what is on its way.
// Nothing here buys anything: it keeps the list and links to the store.
const Reorder = {
	init() {
		Dom.show( Dom.get( "reorder-panel" ) , true );
		Dom.onPress( Dom.get( "reorder-copy" ) , () => this.copy() );
		Pager.sortable( "reorder-table" , () => this.refresh() );
		KitUI.watch( "reorder" , "reorder-panel" , () => this.refresh() );
	},

	why( item ) {
		return item.reorder_reasons.map( ( reason ) => {
			if ( reason === "low" && item.usable_qty === 0 ) return I18n.get( "reorder.reason_out" );
			return KitUI.say( "reorder.reason_" + reason , { date: item.runs_out_on ? KitUI.day( item.runs_out_on ) : "" } );
		} );
	},

	// Its own link, or its Amazon page. Only a web address becomes a link.
	store( item ) {
		const url = /^https?:\/\//i.test( item.url ) ? item.url : item.asin ? "https://www.amazon.com/dp/" + encodeURIComponent( item.asin ) : "";
		if ( url === "" ) return null;
		return Dom.el( "a" , { class: "btn btn-sm btn-outline-secondary" , text: I18n.get( "reorder.store_button" ) , attrs: { href: url , target: "_blank" , rel: "noopener noreferrer" } } );
	},

	buyRow( item ) {
		const refresh = () => this.refresh();
		const edit = KitUI.mayEdit( item );
		// The price is for a pack, in whatever money it was typed in.
		const cost = item.price ? item.price * Math.ceil( item.suggested_qty / item.pack_size ) : 0;
		Dom.get( "reorder-table" ).querySelector( "tbody" ).appendChild( Dom.el( "tr" , { attrs: { "data-key": item.id } , children: [
			KitUI.nameCell( item , true ),
			KitUI.cell( this.why( item ).map( ( line ) => Dom.el( "div" , { text: line } ) ) ),
			KitUI.stockCell( item ),
			KitUI.cell( [
				Dom.el( "div" , { class: "fw-semibold" , text: KitUI.amount( item.suggested_qty , item.unit ) } ),
				cost ? KitUI.small( KitUI.say( "reorder.cost" , { cost: cost.toLocaleString( undefined , { minimumFractionDigits: 2 , maximumFractionDigits: 2 } ) } ) ) : null,
			] ),
			KitUI.cell( [ Dom.rowActions( item.name , [
				this.store( item ),
				KitUI.findButton( item ),
				edit ? KitUI.button( "items.order_button" , () => KitUI.askOrder( item , refresh ) ) : null,
				edit ? KitUI.button( "items.restock_button" , () => KitUI.restock( item , refresh ) ) : null,
			] , 4 ) ] ),
		] } ) );
	},

	wayRow( item ) {
		const refresh = () => this.refresh();
		const edit = KitUI.mayEdit( item );
		Dom.get( "way-table" ).querySelector( "tbody" ).appendChild( Dom.el( "tr" , { attrs: { "data-key": item.id } , children: [
			KitUI.nameCell( item , true ),
			KitUI.cell( [ Dom.el( "div" , { text: KitUI.say( "reorder.ordered" , { qty: KitUI.amount( item.order.qty , item.unit ) , date: KitUI.day( item.order.ordered_on ) } ) } ) ] ),
			KitUI.stockCell( item ),
			KitUI.cell( [ Dom.rowActions( item.name , [
				edit ? KitUI.button( "items.receive_button" , () => KitUI.restock( item , refresh ) ) : null,
				edit ? KitUI.button( "items.unorder_button" , () => KitUI.order( item , null , refresh ) ) : null,
			] ) ] ),
		] } ) );
	},

	async copy() {
		try {
			const items = await KitUI.all( "/api/kit-items" , "items" , { show: "reorder" } );
			const text = items.map( ( item ) => KitUI.amount( item.suggested_qty , item.unit ) + " " + item.name + " (" + item.kit_name + ")" ).join( "\n" );
			try {
				await navigator.clipboard.writeText( text );
				Dom.toast( I18n.get( "reorder.copied" ) , "ok" );
			} catch ( refused ) {
				// No clipboard on a plain http page: a file is the next best thing.
				Dom.download( "shopping-list.txt" , text + "\n" );
			}
		} catch ( error ) {
			App.showError( Dom.worded( error ) );
		}
	},

	async refresh() {
		KitUI.started = performance.now();
		const [ buy ] = await Promise.all( [
			KitUI.load( "reorder-table" , { show: "reorder" } , this.buyRow.bind( this ) ),
			KitUI.load( "way-table" , { show: "on_order" } , this.wayRow.bind( this ) ),
		] );
		if ( buy ) Dom.show( Dom.get( "reorder-copy" ) , buy.total > 0 );
	},
};
