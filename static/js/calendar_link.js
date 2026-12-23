// The Calendar card on Account: the secret address a calendar app reads your
// kits' dates from. Shown once, when it is made; the server keeps only a hash.
const CalendarLink = {
	async init( me ) {
		// Looking through a view link, the server refuses all of it.
		if ( me.viewing ) return;
		Dom.onPress( Dom.get( "calendar-make" ) , () => this.make() );
		Dom.onPress( Dom.get( "calendar-revoke" ) , () => this.revoke() );
		Dom.onPress( Dom.get( "calendar-copy" ) , () => Dom.copy( Dom.get( "calendar-value" ) ) );
		try {
			this.paint( ( await Api.request( "/api/calendar-link" ) ).created_at );
			Dom.show( Dom.get( "calendar-panel" ) , true );
		} catch ( error ) {
			App.showError( Dom.worded( error ) );
		}
	},

	paint( created ) {
		this.created = created;
		Dom.text( Dom.get( "calendar-made" ) , created ? KitUI.say( "calendar.made" , { when: new Date( created ).toLocaleDateString() } ) : "" );
		Dom.show( Dom.get( "calendar-made" ) , Boolean( created ) );
		Dom.show( Dom.get( "calendar-revoke" ) , Boolean( created ) );
		Dom.text( Dom.get( "calendar-make-text" ) , I18n.get( created ? "calendar.replace_button" : "calendar.make_button" ) );
	},

	hide() {
		Dom.text( Dom.get( "calendar-value" ) , "" );
		Dom.get( "calendar-open" ).removeAttribute( "href" );
		Dom.show( Dom.get( "calendar-box" ) , false );
	},

	async make() {
		if ( this.created && !await Dom.confirm( I18n.get( "calendar.replace_confirm" ) ) ) return;
		try {
			const link = await Api.post( "/api/calendar-link" );
			const url = window.location.origin + link.calendar_path;
			Dom.text( Dom.get( "calendar-value" ) , url );
			// webcal: is what calendar apps answer to; it means "subscribe to this".
			Dom.get( "calendar-open" ).href = url.replace( /^https?:/ , "webcal:" );
			Dom.show( Dom.get( "calendar-box" ) , true );
			this.paint( link.created_at );
		} catch ( error ) {
			App.showError( Dom.worded( error ) );
		}
	},

	async revoke() {
		if ( !await Dom.confirm( I18n.get( "calendar.revoke_confirm" ) ) ) return;
		try {
			await Api.post( "/api/calendar-link/revoke" );
			this.hide();
			this.paint( null );
			Dom.toast( I18n.get( "calendar.revoked" ) , "ok" );
		} catch ( error ) {
			App.showError( Dom.worded( error ) );
		}
	},
};
