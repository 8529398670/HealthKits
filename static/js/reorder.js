// The Reorder screen: what to buy across every kit, and what is on its way.
// Nothing here buys anything: it keeps the list and links to the store.
//
// A row is a group from GET /api/reorder: one thing, however many kits need it,
// with the item in each kit in group.items and the numbers over all of them, for
// each unit they are counted in, in group.amounts.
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

	// The name, and under it each kit with what it says about itself.
	nameCell( group , line ) {
		return KitUI.cell( [ KitUI.withPicture( group , [
			Dom.el( "div" , { class: "fw-semibold" , text: group.name } ),
			...group.items.map( ( item ) => Dom.el( "div" , { class: "small" , children: [
				KitUI.kitLink( item ),
				group.items.length > 1 ? Dom.el( "span" , { class: "text-body-secondary" , text: " " + line( item ) } ) : null,
			].filter( Boolean ) } ) ),
		] ) ] , "text-break" );
	},

	stockCell( group ) {
		if ( group.items.length === 1 ) return KitUI.stockCell( group.items[ 0 ] );
		const expired = group.items.reduce( ( sum , item ) => sum + item.expired_qty , 0 );
		return KitUI.cell( [
			...group.amounts.map( ( each ) => Dom.el( "div" , { text: KitUI.say( "items.stock" , { have: KitUI.number( each.usable_qty ) , target: KitUI.number( each.target_qty ) , unit: each.unit } ) } ) ),
			expired > 0 ? Dom.el( "div" , { class: "small text-danger" , text: KitUI.say( "items.stock_expired" , { count: KitUI.number( expired ) } ) } ) : null,
		] );
	},

	// An action for one kit, named for it when the row stands for several.
	forKit( group , item , key , run ) {
		if ( !KitUI.mayEdit( item ) ) return null;
		const button = KitUI.button( key , run );
		if ( group.items.length > 1 ) Dom.text( button , KitUI.say( "reorder.for_kit" , { action: I18n.get( key ) , kit: item.kit_name } ) );
		return button;
	},

	row( table , group , cells ) {
		Dom.get( table ).querySelector( "tbody" ).appendChild( Dom.el( "tr" , { attrs: { "data-key": group.items[ 0 ].id } , children: cells } ) );
	},

	buyRow( group ) {
		const refresh = () => this.refresh();
		const many = group.items.length > 1;
		const mine = group.items.filter( ( item ) => KitUI.mayEdit( item ) );
		const needs = ( item ) => KitUI.say( "reorder.kit_needs" , { qty: KitUI.amount( item.needed_qty , item.unit ) } );
		const first = [
			this.store( group ),
			KitUI.findButton( group ),
			mine.length > 0 ? KitUI.button( "items.order_button" , () => ( mine.length > 1 ? this.askOrders( group , mine , refresh ) : KitUI.askOrder( mine[ 0 ] , refresh ) ) ) : null,
		].filter( Boolean );
		// One for each kit is too many for the row: with several they fold away.
		const restock = group.items.map( ( item ) => this.forKit( group , item , "items.restock_button" , () => KitUI.restock( item , refresh ) ) );
		this.row( "reorder-table" , group , [
			this.nameCell( group , needs ),
			KitUI.cell( Array.from( new Set( group.items.flatMap( ( item ) => this.why( item ) ) ) ).map( ( line ) => Dom.el( "div" , { text: line } ) ) ),
			this.stockCell( group ),
			KitUI.cell( group.amounts.flatMap( ( each ) => [
				Dom.el( "div" , { class: "fw-semibold" , text: KitUI.amount( each.suggested_qty , each.unit ) } ),
				many && each.needed_qty !== each.suggested_qty ? KitUI.small( KitUI.say( "reorder.needed" , { qty: KitUI.amount( each.needed_qty , each.unit ) } ) ) : null,
				each.cost ? KitUI.small( KitUI.say( "reorder.cost" , { cost: each.cost.toLocaleString( undefined , { minimumFractionDigits: 2 , maximumFractionDigits: 2 } ) } ) ) : null,
			] ) ),
			KitUI.cell( [ Dom.rowActions( group.name , [ ...first , ...restock ] , many ? first.length : 4 ) ] ),
		] );
	},

	wayRow( group ) {
		const refresh = () => this.refresh();
		const ordered = ( item ) => KitUI.say( "reorder.ordered" , { qty: KitUI.amount( item.order.qty , item.unit ) , date: KitUI.day( item.order.ordered_on ) } );
		this.row( "way-table" , group , [
			this.nameCell( group , ordered ),
			KitUI.cell( group.items.length === 1
				? [ Dom.el( "div" , { text: ordered( group.items[ 0 ] ) } ) ]
				: group.amounts.map( ( each ) => Dom.el( "div" , { text: KitUI.amount( each.ordered_qty , each.unit ) } ) ) ),
			this.stockCell( group ),
			KitUI.cell( [ Dom.rowActions( group.name , [
				...group.items.map( ( item ) => this.forKit( group , item , "items.receive_button" , () => KitUI.restock( item , refresh ) ) ),
				...group.items.map( ( item ) => this.forKit( group , item , "items.unorder_button" , () => KitUI.order( item , null , refresh ) ) ),
			] ) ] ),
		] );
	},

	// How many of one order go to each kit: what it needs, and what is left over
	// from whole packs to the first that counts in that unit.
	split( group , items ) {
		const spare = new Map( group.amounts.map( ( each ) => [ each.unit.toLowerCase() , Math.max( each.suggested_qty - each.needed_qty , 0 ) ] ) );
		return items.map( ( item ) => {
			const unit = item.unit.toLowerCase();
			const extra = spare.get( unit ) || 0;
			spare.set( unit , 0 );
			return Math.round( ( item.needed_qty + extra ) * 100 ) / 100;
		} );
	},

	async askOrders( group , items , refresh ) {
		const qty = this.split( group , items );
		const done = await Dom.form( {
			title: KitUI.say( "items.order_heading" , { name: group.name } ),
			submit: I18n.get( "items.order_button" ),
			fields: items.map( ( item , index ) => ( {
				name: "kit" + index , label: KitUI.say( "reorder.order_for" , { kit: item.kit_name } ) , type: "number" , min: 0 , max: 100000 , step: "any" , value: qty[ index ],
			} ) ),
			save: ( values ) => {
				const orders = items.map( ( item , index ) => ( { item: item , order: { qty: values[ "kit" + index ] } } ) ).filter( ( each ) => each.order.qty > 0 );
				if ( orders.length === 0 ) throw new Error( "bad_quantity" );
				return KitUI.sendOrders( orders , refresh );
			},
		} );
		if ( done ) await refresh();
	},

	// "2 box Gauze (Car)", or with how many go to each: "5 box Gauze (Car 2, Home 3)".
	shoppingLine( group ) {
		const kits = group.items.map( ( item ) => ( group.items.length > 1 ? item.kit_name + " " + KitUI.number( item.needed_qty ) : item.kit_name ) );
		return group.amounts.map( ( each ) => KitUI.amount( each.suggested_qty , each.unit ) ).join( " + " ) + " " + group.name + " (" + kits.join( ", " ) + ")";
	},

	async copy() {
		try {
			const groups = await KitUI.all( "/api/reorder" , "groups" , {} );
			const text = groups.map( ( group ) => this.shoppingLine( group ) ).join( "\n" );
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

	load( table , show , renderRow ) {
		const { sort , dir } = Pager.params( table );
		return Pager.load( table , "groups" , ( offset ) => Api.request( "/api/reorder" + Api.query( { sort: sort , dir: dir , show: show , limit: KitUI.pageSize , offset: offset || 0 } ) ) , renderRow.bind( this ) );
	},

	async refresh() {
		KitUI.started = performance.now();
		const [ buy ] = await Promise.all( [
			this.load( "reorder-table" , "reorder" , this.buyRow ),
			this.load( "way-table" , "on_order" , this.wayRow ),
		] );
		if ( buy ) Dom.show( Dom.get( "reorder-copy" ) , buy.total > 0 );
	},
};
