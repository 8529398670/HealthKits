# Health Kits MCP tools

This file is generated: do not edit it. Change the tools next to their handlers and run `scripts/api_docs.sh`. Every route is in [api.md](api.md).

Every tool POST /mcp offers. Written by scripts/api_docs.sh from the registered tools; do not edit by hand. A key sees the tools its role allows (adminOnly ones need an admin key), and a tool whose feature is switched off answers like one that does not exist. route is the HTTP route the tool stands for, with the same rules; http_only are the routes a key may call that have no tool, and why.

|  |  |
|---|---|
| Endpoint | `POST /mcp` |
| Transport | Streamable HTTP, stateless: one JSON-RPC message per POST, a JSON reply |
| Auth | Authorization: Bearer <API key> |

| Tool | Route | Who | What |
|---|---|---|---|
| [`admin_cancel_login_link`](#admin_cancel_login_link) | [`POST /api/admin/users/{user_id}/cancel-login-link`](api.md#post-apiadminusersuser_idcancel-login-link) | admin keys | Stop an account's login link working (admin) |
| [`admin_cancel_login_link_bulk`](#admin_cancel_login_link_bulk) | [`POST /api/bulk/admin/users/cancel-login-link`](api.md#post-apibulkadminuserscancel-login-link) | admin keys | Stop an account's login link working, for many at once (admin) |
| [`admin_copy_user_data`](#admin_copy_user_data) | [`POST /api/admin/users/{user_id}/copy-from`](api.md#post-apiadminusersuser_idcopy-from) | admin keys | Copy another account's data into this one (admin) |
| [`admin_create_invite_link`](#admin_create_invite_link) | [`POST /api/admin/invite-links`](api.md#post-apiadmininvite-links) | admin keys | Create an invite link (admin) |
| [`admin_create_mirror`](#admin_create_mirror) | [`POST /api/admin/mirrors`](api.md#post-apiadminmirrors) | admin keys | Mirror one account's data into another (admin) |
| [`admin_create_user`](#admin_create_user) | [`POST /api/admin/users`](api.md#post-apiadminusers) | admin keys | Create an account (admin) |
| [`admin_create_view_link`](#admin_create_view_link) | [`POST /api/admin/users/{user_id}/view-links`](api.md#post-apiadminusersuser_idview-links) | admin keys | Make a view link to an account (admin) |
| [`admin_delete_invite_link`](#admin_delete_invite_link) | [`POST /api/admin/invite-links/{link_id}/delete`](api.md#post-apiadmininvite-linkslink_iddelete) | admin keys | Delete an invite link (admin) |
| [`admin_delete_invite_link_bulk`](#admin_delete_invite_link_bulk) | [`POST /api/bulk/admin/invite-links/delete`](api.md#post-apibulkadmininvite-linksdelete) | admin keys | Delete an invite link, for many at once (admin) |
| [`admin_delete_mirror`](#admin_delete_mirror) | [`POST /api/admin/mirrors/{mirror_id}/delete`](api.md#post-apiadminmirrorsmirror_iddelete) | admin keys | End a mirror (admin) |
| [`admin_delete_user`](#admin_delete_user) | [`POST /api/admin/users/{user_id}/delete`](api.md#post-apiadminusersuser_iddelete) | admin keys | Delete an account (admin) |
| [`admin_delete_user_bulk`](#admin_delete_user_bulk) | [`POST /api/bulk/admin/users/delete`](api.md#post-apibulkadminusersdelete) | admin keys | Delete an account, for many at once (admin) |
| [`admin_get_theme_defaults`](#admin_get_theme_defaults) | [`GET /api/admin/theme-defaults`](api.md#get-apiadmintheme-defaults) | admin keys | Default themes (admin) |
| [`admin_list_files`](#admin_list_files) | [`GET /api/admin/files`](api.md#get-apiadminfiles) | admin keys | List everyone's files (admin) |
| [`admin_list_invite_links`](#admin_list_invite_links) | [`GET /api/admin/invite-links`](api.md#get-apiadmininvite-links) | admin keys | List invite links (admin) |
| [`admin_list_mirrors`](#admin_list_mirrors) | [`GET /api/admin/mirrors`](api.md#get-apiadminmirrors) | admin keys | Mirrors between accounts (admin) |
| [`admin_list_user_sessions`](#admin_list_user_sessions) | [`GET /api/admin/users/{user_id}/sessions`](api.md#get-apiadminusersuser_idsessions) | admin keys | An account's signed-in devices (admin) |
| [`admin_list_users`](#admin_list_users) | [`GET /api/admin/users`](api.md#get-apiadminusers) | admin keys | List users (admin) |
| [`admin_list_view_links`](#admin_list_view_links) | [`GET /api/admin/users/{user_id}/view-links`](api.md#get-apiadminusersuser_idview-links) | admin keys | An account's view links (admin) |
| [`admin_reissue_login`](#admin_reissue_login) | [`POST /api/admin/users/{user_id}/reissue-login`](api.md#post-apiadminusersuser_idreissue-login) | admin keys | A new login link for an account (admin) |
| [`admin_rename_invite_link`](#admin_rename_invite_link) | [`POST /api/admin/invite-links/{link_id}/rename`](api.md#post-apiadmininvite-linkslink_idrename) | admin keys | Rename an invite link (admin) |
| [`admin_rename_user`](#admin_rename_user) | [`POST /api/admin/users/{user_id}/rename`](api.md#post-apiadminusersuser_idrename) | admin keys | Rename someone (admin) |
| [`admin_reset_two_factor`](#admin_reset_two_factor) | [`POST /api/admin/users/{user_id}/reset-two-factor`](api.md#post-apiadminusersuser_idreset-two-factor) | admin keys | Turn off an account's two-factor (admin) |
| [`admin_reset_two_factor_bulk`](#admin_reset_two_factor_bulk) | [`POST /api/bulk/admin/users/reset-two-factor`](api.md#post-apibulkadminusersreset-two-factor) | admin keys | Turn off an account's two-factor, for many at once (admin) |
| [`admin_restore_invite_link`](#admin_restore_invite_link) | [`POST /api/admin/invite-links/{link_id}/restore`](api.md#post-apiadmininvite-linkslink_idrestore) | admin keys | Undo deleting an invite link (admin) |
| [`admin_restore_invite_link_bulk`](#admin_restore_invite_link_bulk) | [`POST /api/bulk/admin/invite-links/restore`](api.md#post-apibulkadmininvite-linksrestore) | admin keys | Undo deleting an invite link, for many at once (admin) |
| [`admin_revoke_access`](#admin_revoke_access) | [`POST /api/admin/users/{user_id}/revoke-access`](api.md#post-apiadminusersuser_idrevoke-access) | admin keys | Revoke a user's access (admin) |
| [`admin_revoke_access_bulk`](#admin_revoke_access_bulk) | [`POST /api/bulk/admin/users/revoke-access`](api.md#post-apibulkadminusersrevoke-access) | admin keys | Revoke a user's access, for many at once (admin) |
| [`admin_revoke_invite_link`](#admin_revoke_invite_link) | [`POST /api/admin/invite-links/{link_id}/revoke`](api.md#post-apiadmininvite-linkslink_idrevoke) | admin keys | Switch off an invite link (admin) |
| [`admin_revoke_invite_link_bulk`](#admin_revoke_invite_link_bulk) | [`POST /api/bulk/admin/invite-links/revoke`](api.md#post-apibulkadmininvite-linksrevoke) | admin keys | Switch off an invite link, for many at once (admin) |
| [`admin_revoke_user_session`](#admin_revoke_user_session) | [`POST /api/admin/users/{user_id}/sessions/{session_id}/revoke`](api.md#post-apiadminusersuser_idsessionssession_idrevoke) | admin keys | Sign out one of an account's devices (admin) |
| [`admin_revoke_user_session_bulk`](#admin_revoke_user_session_bulk) | [`POST /api/bulk/admin/users/sessions/revoke`](api.md#post-apibulkadminuserssessionsrevoke) | admin keys | Sign out one of an account's devices, for many at once (admin) |
| [`admin_revoke_view_link`](#admin_revoke_view_link) | [`POST /api/admin/users/{user_id}/view-links/{link_id}/revoke`](api.md#post-apiadminusersuser_idview-linkslink_idrevoke) | admin keys | Stop an account's view link (admin) |
| [`admin_set_invite_link_limits`](#admin_set_invite_link_limits) | [`POST /api/admin/invite-links/{link_id}/limits`](api.md#post-apiadmininvite-linkslink_idlimits) | admin keys | Change an invite link's places and expiry (admin) |
| [`admin_set_theme_defaults`](#admin_set_theme_defaults) | [`POST /api/admin/theme-defaults`](api.md#post-apiadmintheme-defaults) | admin keys | Replace the default themes (admin) |
| [`admin_set_user_disabled`](#admin_set_user_disabled) | [`POST /api/admin/users/{user_id}/disabled`](api.md#post-apiadminusersuser_iddisabled) | admin keys | Disable or enable a user (admin) |
| [`admin_set_user_disabled_bulk`](#admin_set_user_disabled_bulk) | [`POST /api/bulk/admin/users/disabled`](api.md#post-apibulkadminusersdisabled) | admin keys | Disable or enable a user, for many at once (admin) |
| [`admin_set_user_expiry`](#admin_set_user_expiry) | [`POST /api/admin/users/{user_id}/expiry`](api.md#post-apiadminusersuser_idexpiry) | admin keys | Set when an account expires (admin) |
| [`admin_set_user_role`](#admin_set_user_role) | [`POST /api/admin/users/{user_id}/role`](api.md#post-apiadminusersuser_idrole) | admin keys | Change an account's role (admin) |
| [`admin_set_user_role_bulk`](#admin_set_user_role_bulk) | [`POST /api/bulk/admin/users/role`](api.md#post-apibulkadminusersrole) | admin keys | Change an account's role, for many at once (admin) |
| [`admin_set_user_theme`](#admin_set_user_theme) | [`POST /api/admin/users/{user_id}/theme`](api.md#post-apiadminusersuser_idtheme) | admin keys | Give an account a theme (admin) |
| [`admin_storage`](#admin_storage) | [`GET /api/admin/storage`](api.md#get-apiadminstorage) | admin keys | Storage for everyone (admin) |
| [`admin_switch_on_invite_link`](#admin_switch_on_invite_link) | [`POST /api/admin/invite-links/{link_id}/switch-on`](api.md#post-apiadmininvite-linkslink_idswitch-on) | admin keys | Switch an invite link back on (admin) |
| [`admin_switch_on_invite_link_bulk`](#admin_switch_on_invite_link_bulk) | [`POST /api/bulk/admin/invite-links/switch-on`](api.md#post-apibulkadmininvite-linksswitch-on) | admin keys | Switch an invite link back on, for many at once (admin) |
| [`admin_sync_mirror`](#admin_sync_mirror) | [`POST /api/admin/mirrors/{mirror_id}/sync`](api.md#post-apiadminmirrorsmirror_idsync) | admin keys | Bring a mirror up to date now (admin) |
| [`cancel_my_login_link`](#cancel_my_login_link) | [`POST /api/account/login-link/cancel`](api.md#post-apiaccountlogin-linkcancel) | any key | Stop your own login link working |
| [`create_my_login_link`](#create_my_login_link) | [`POST /api/account/login-link`](api.md#post-apiaccountlogin-link) | any key | A login link for yourself |
| [`files_delete`](#files_delete) | [`POST /api/files/{file_id}/delete`](api.md#post-apifilesfile_iddelete) | any key | Delete a file |
| [`files_delete_bulk`](#files_delete_bulk) | [`POST /api/bulk/files/delete`](api.md#post-apibulkfilesdelete) | any key | Delete a file, for many at once |
| [`files_download_url`](#files_download_url) | [`GET /api/files/{file_id}/download`](api.md#get-apifilesfile_iddownload) | any key | Where to download a file |
| [`files_finish_upload`](#files_finish_upload) | [`POST /api/files/{file_id}/finish`](api.md#post-apifilesfile_idfinish) | any key | Finish an upload |
| [`files_get`](#files_get) | [`GET /api/files/{file_id}`](api.md#get-apifilesfile_id) | any key | One of your files |
| [`files_list`](#files_list) | [`GET /api/files`](api.md#get-apifiles) | any key | List your files |
| [`files_rename`](#files_rename) | [`POST /api/files/{file_id}/rename`](api.md#post-apifilesfile_idrename) | any key | Rename a file |
| [`files_restore`](#files_restore) | [`POST /api/files/{file_id}/restore`](api.md#post-apifilesfile_idrestore) | any key | Restore a deleted file |
| [`files_restore_bulk`](#files_restore_bulk) | [`POST /api/bulk/files/restore`](api.md#post-apibulkfilesrestore) | any key | Restore a deleted file, for many at once |
| [`files_start_upload`](#files_start_upload) | [`POST /api/files`](api.md#post-apifiles) | any key | Start uploading a file |
| [`kit_items_add`](#kit_items_add) | [`POST /api/kits/{kit_id}/items`](api.md#post-apikitskit_iditems) | any key | Add an item |
| [`kit_items_copy`](#kit_items_copy) | [`POST /api/kits/{kit_id}/items/{item_id}/copy`](api.md#post-apikitskit_iditemsitem_idcopy) | any key | Copy an item to another kit |
| [`kit_items_count`](#kit_items_count) | [`POST /api/kits/{kit_id}/items/{item_id}/count`](api.md#post-apikitskit_iditemsitem_idcount) | any key | Correct an item's stock |
| [`kit_items_count_bulk`](#kit_items_count_bulk) | [`POST /api/bulk/kits/items/count`](api.md#post-apibulkkitsitemscount) | any key | Correct an item's stock, for many at once |
| [`kit_items_delete`](#kit_items_delete) | [`POST /api/kits/{kit_id}/items/{item_id}/delete`](api.md#post-apikitskit_iditemsitem_iddelete) | any key | Remove an item |
| [`kit_items_delete_bulk`](#kit_items_delete_bulk) | [`POST /api/bulk/kits/items/delete`](api.md#post-apibulkkitsitemsdelete) | any key | Remove an item, for many at once |
| [`kit_items_discard`](#kit_items_discard) | [`POST /api/kits/{kit_id}/items/{item_id}/discard`](api.md#post-apikitskit_iditemsitem_iddiscard) | any key | Throw stock out |
| [`kit_items_discard_bulk`](#kit_items_discard_bulk) | [`POST /api/bulk/kits/items/discard`](api.md#post-apibulkkitsitemsdiscard) | any key | Throw stock out, for many at once |
| [`kit_items_edit`](#kit_items_edit) | [`POST /api/kits/{kit_id}/items/{item_id}`](api.md#post-apikitskit_iditemsitem_id) | any key | Change an item |
| [`kit_items_edit_bulk`](#kit_items_edit_bulk) | [`POST /api/bulk/kits/items`](api.md#post-apibulkkitsitems) | any key | Change an item, for many at once |
| [`kit_items_get`](#kit_items_get) | [`GET /api/kits/{kit_id}/items/{item_id}`](api.md#get-apikitskit_iditemsitem_id) | any key | Read an item |
| [`kit_items_import`](#kit_items_import) | [`POST /api/kits/{kit_id}/import`](api.md#post-apikitskit_idimport) | any key | Add many items |
| [`kit_items_list`](#kit_items_list) | [`GET /api/kit-items`](api.md#get-apikit-items) | any key | Find items across kits |
| [`kit_items_mark_ordered`](#kit_items_mark_ordered) | [`POST /api/kits/{kit_id}/items/{item_id}/order`](api.md#post-apikitskit_iditemsitem_idorder) | any key | Mark an item ordered |
| [`kit_items_mark_ordered_bulk`](#kit_items_mark_ordered_bulk) | [`POST /api/bulk/kits/items/order`](api.md#post-apibulkkitsitemsorder) | any key | Mark an item ordered, for many at once |
| [`kit_items_move`](#kit_items_move) | [`POST /api/kits/{kit_id}/items/{item_id}/move`](api.md#post-apikitskit_iditemsitem_idmove) | any key | Move an item to another kit |
| [`kit_items_move_bulk`](#kit_items_move_bulk) | [`POST /api/bulk/kits/items/move`](api.md#post-apibulkkitsitemsmove) | any key | Move an item to another kit, for many at once |
| [`kit_items_restock`](#kit_items_restock) | [`POST /api/kits/{kit_id}/items/{item_id}/restock`](api.md#post-apikitskit_iditemsitem_idrestock) | any key | Restock an item |
| [`kit_items_restock_bulk`](#kit_items_restock_bulk) | [`POST /api/bulk/kits/items/restock`](api.md#post-apibulkkitsitemsrestock) | any key | Restock an item, for many at once |
| [`kit_items_restore`](#kit_items_restore) | [`POST /api/kits/{kit_id}/items/{item_id}/restore`](api.md#post-apikitskit_iditemsitem_idrestore) | any key | Restore a removed item |
| [`kit_items_restore_bulk`](#kit_items_restore_bulk) | [`POST /api/bulk/kits/items/restore`](api.md#post-apibulkkitsitemsrestore) | any key | Restore a removed item, for many at once |
| [`kit_items_suggest_kits`](#kit_items_suggest_kits) | [`POST /api/import/sort`](api.md#post-apiimportsort) | any key | Suggest kits for items |
| [`kit_items_undo`](#kit_items_undo) | [`POST /api/kits/{kit_id}/items/{item_id}/undo`](api.md#post-apikitskit_iditemsitem_idundo) | any key | Undo a stock change |
| [`kit_items_undo_import`](#kit_items_undo_import) | [`POST /api/kits/{kit_id}/import/{batch_id}/undo`](api.md#post-apikitskit_idimportbatch_idundo) | any key | Undo an import |
| [`kit_items_use`](#kit_items_use) | [`POST /api/kits/{kit_id}/items/{item_id}/use`](api.md#post-apikitskit_iditemsitem_iduse) | any key | Use an item |
| [`kit_items_use_bulk`](#kit_items_use_bulk) | [`POST /api/bulk/kits/items/use`](api.md#post-apibulkkitsitemsuse) | any key | Use an item, for many at once |
| [`kit_templates_list`](#kit_templates_list) | [`GET /api/kit-templates`](api.md#get-apikit-templates) | any key | List starter kits |
| [`kits_create`](#kits_create) | [`POST /api/kits`](api.md#post-apikits) | any key | Make a kit |
| [`kits_delete`](#kits_delete) | [`POST /api/kits/{kit_id}/delete`](api.md#post-apikitskit_iddelete) | any key | Delete a kit |
| [`kits_delete_bulk`](#kits_delete_bulk) | [`POST /api/bulk/kits/delete`](api.md#post-apibulkkitsdelete) | any key | Delete a kit, for many at once |
| [`kits_duplicate`](#kits_duplicate) | [`POST /api/kits/{kit_id}/duplicate`](api.md#post-apikitskit_idduplicate) | any key | Copy a kit |
| [`kits_edit`](#kits_edit) | [`POST /api/kits/{kit_id}`](api.md#post-apikitskit_id) | any key | Change a kit |
| [`kits_export`](#kits_export) | [`GET /api/kits/{kit_id}/export`](api.md#get-apikitskit_idexport) | any key | Export a kit |
| [`kits_get`](#kits_get) | [`GET /api/kits/{kit_id}`](api.md#get-apikitskit_id) | any key | Read a kit |
| [`kits_list`](#kits_list) | [`GET /api/kits`](api.md#get-apikits) | any key | List kits |
| [`kits_mark_checked`](#kits_mark_checked) | [`POST /api/kits/{kit_id}/checked`](api.md#post-apikitskit_idchecked) | any key | Mark a kit checked |
| [`kits_overview`](#kits_overview) | [`GET /api/overview`](api.md#get-apioverview) | any key | Count what needs doing |
| [`kits_reorder_list`](#kits_reorder_list) | [`GET /api/reorder`](api.md#get-apireorder) | any key | List what to buy |
| [`kits_restore`](#kits_restore) | [`POST /api/kits/{kit_id}/restore`](api.md#post-apikitskit_idrestore) | any key | Restore a deleted kit |
| [`kits_restore_bulk`](#kits_restore_bulk) | [`POST /api/bulk/kits/restore`](api.md#post-apibulkkitsrestore) | any key | Restore a deleted kit, for many at once |
| [`kits_share`](#kits_share) | [`POST /api/kits/{kit_id}/share`](api.md#post-apikitskit_idshare) | any key | Share a kit |
| [`kits_unshare`](#kits_unshare) | [`POST /api/kits/{kit_id}/share/{user_id}/remove`](api.md#post-apikitskit_idshareuser_idremove) | any key | Stop sharing a kit |
| [`label_my_session`](#label_my_session) | [`POST /api/account/sessions/{session_id}/label`](api.md#post-apiaccountsessionssession_idlabel) | any key | Name one of your devices |
| [`list_my_sessions`](#list_my_sessions) | [`GET /api/account/sessions`](api.md#get-apiaccountsessions) | any key | Your signed-in devices |
| [`list_team`](#list_team) | [`GET /api/team`](api.md#get-apiteam) | any key | List team |
| [`mint_api_key`](#mint_api_key) | [`POST /api/keys/self/mint`](api.md#post-apikeysselfmint) | any key | Make a short-lived key for an agent |
| [`my_storage`](#my_storage) | [`GET /api/account/storage`](api.md#get-apiaccountstorage) | any key | Your storage |
| [`rename_account`](#rename_account) | [`POST /api/account/rename`](api.md#post-apiaccountrename) | any key | Rename your account |
| [`revoke_my_other_sessions`](#revoke_my_other_sessions) | [`POST /api/account/sessions/revoke-others`](api.md#post-apiaccountsessionsrevoke-others) | any key | Sign out all your devices |
| [`revoke_my_session`](#revoke_my_session) | [`POST /api/account/sessions/{session_id}/revoke`](api.md#post-apiaccountsessionssession_idrevoke) | any key | Sign out one of your devices |
| [`revoke_my_session_bulk`](#revoke_my_session_bulk) | [`POST /api/bulk/account/sessions/revoke`](api.md#post-apibulkaccountsessionsrevoke) | any key | Sign out one of your devices, for many at once |
| [`set_shortcuts`](#set_shortcuts) | [`POST /api/account/shortcuts`](api.md#post-apiaccountshortcuts) | any key | Change your keyboard shortcuts |
| [`set_theme`](#set_theme) | [`POST /api/account/theme`](api.md#post-apiaccounttheme) | any key | Pick your theme |
| [`set_themes`](#set_themes) | [`POST /api/account/themes`](api.md#post-apiaccountthemes) | any key | Replace your own themes |
| [`whoami`](#whoami) | [`GET /api/me`](api.md#get-apime) | any key | Who am I |

## admin_cancel_login_link

Void an account's live login link without making a new one: a link that went somewhere it should not have. Devices it already signed in stay signed in; admin_revoke_access ends those too. Answers with removed: 0 or 1.

|  |  |
|---|---|
| Route | [`POST /api/admin/users/{user_id}/cancel-login-link`](api.md#post-apiadminusersuser_idcancel-login-link) |
| Read only | no |
| Destructive | yes |

**Arguments**

| Field | Type | Required | Limits | Description |
|---|---|---|---|---|
| `user_id` | integer | yes | at least 1 | The account's id, from GET /api/admin/users (admin_list_users over MCP). |

## admin_cancel_login_link_bulk

Runs admin_cancel_login_link once per item: items holds each call's arguments, shared the arguments they have in common (an item's own win). In order; one failing does not stop the rest, and the reply says how each went. At most 100 items.

|  |  |
|---|---|
| Route | [`POST /api/bulk/admin/users/cancel-login-link`](api.md#post-apibulkadminuserscancel-login-link) |
| Read only | no |
| Destructive | yes |

**Arguments**

| Field | Type | Required | Limits | Description |
|---|---|---|---|---|
| `items` | array of object | yes |  | One entry per thing to change: its id, and any field that differs from shared. |
| `items[].user_id` | integer | yes | at least 1 | The account's id, from GET /api/admin/users (admin_list_users over MCP). |
| `shared` | object | no |  | Fields every item gets, unless the item sets its own. |

## admin_copy_user_data

Copies what from_user_id made in the app (its themes and shortcuts, its files, and the app's own records) to user_id, as new records, in one step: all of it or none. Sessions, API keys, login and invite links, webhooks, the password, the PIN and two-factor are never copied. Themes and shortcuts are copied only to an account with none of its own. 409 when either account is the owner, an owner seat or a service account; the owner rule applies to both accounts. dry_run says what would be copied and writes nothing.

|  |  |
|---|---|
| Route | [`POST /api/admin/users/{user_id}/copy-from`](api.md#post-apiadminusersuser_idcopy-from) |
| Read only | no |
| Destructive | no |

**Arguments**

| Field | Type | Required | Limits | Description |
|---|---|---|---|---|
| `dry_run` | boolean | no |  | Say what would be copied, and write nothing. |
| `from_user_id` | integer | yes | at least 1 | The account whose data is copied. user_id, in the path, receives the copy. |
| `on_name_clash` | string | no | one of `suffix`, `merge`, `skip` | A record whose name the target already has: suffix (the default) copies it with " (from <source's name>)" added; merge puts its items into the target's record of that name where the part supports it, and is suffix elsewhere; skip leaves it out. |
| `user_id` | integer | yes | at least 1 | The account's id, from GET /api/admin/users (admin_list_users over MCP). |

## admin_create_invite_link

One link for a group: each person who opens it joins as a new account with role (user, the default, or viewer), up to max_uses people, for days days. Answers with join_url (shown only now) and the link's details. Revoking or deleting this API key switches the link off.

|  |  |
|---|---|
| Route | [`POST /api/admin/invite-links`](api.md#post-apiadmininvite-links) |
| Read only | no |
| Destructive | no |

**Arguments**

| Field | Type | Required | Limits | Description |
|---|---|---|---|---|
| `days` | integer | yes | 1 to 365 |  |
| `label` | string | yes | 1 to 80 characters |  |
| `max_uses` | integer | yes | 1 to 1000 |  |
| `role` | string | no | one of `user`, `viewer`; default `user` | The role each person who joins gets: user, or viewer (reads only). |

## admin_create_mirror

Copies what from_user_id makes in the app to to_user_id, and keeps the copies current: new records, changes and deletes follow within about a minute. two_way mirrors to_user_id's back as well; when a record changed on both sides, the later change wins. Records that arrived through a mirror are never mirrored onward. The parts are copy-from's (themes and shortcuts are not mirrored); the refusals are copy-from's, plus 409 when the two accounts already have a mirror. The first sync runs now, and the reply carries its report.

|  |  |
|---|---|
| Route | [`POST /api/admin/mirrors`](api.md#post-apiadminmirrors) |
| Read only | no |
| Destructive | no |

**Arguments**

| Field | Type | Required | Limits | Description |
|---|---|---|---|---|
| `from_user_id` | integer | yes | at least 1 | The account whose data is mirrored. |
| `on_name_clash` | string | no | one of `suffix`, `merge`, `skip` | A record whose name the other account already has: suffix (the default) copies it with " (from <name>)" added; skip leaves it out. merge is suffix here. |
| `to_user_id` | integer | yes | at least 1 | The account that receives the copies. |
| `two_way` | boolean | no |  | Mirror to_user_id's data back to from_user_id too. When a record changed on both sides, the later change wins. |

## admin_create_user

Make a new account and its first login link, to hand to the person. role is admin, user or viewer (reads only). account_expires_at, when given, is when the account stops working. Answers with user_id and the link. Answers with login_url (open it to sign in; it works once unless max_uses says otherwise), expires_at and max_uses. Any older link the account could still use stops working; its signed-in devices stay signed in. Revoking or deleting this API key voids the link while it is unused, and signs out every device it signed in.

|  |  |
|---|---|
| Route | [`POST /api/admin/users`](api.md#post-apiadminusers) |
| Read only | no |
| Destructive | no |

**Arguments**

| Field | Type | Required | Limits | Description |
|---|---|---|---|---|
| `account_expires_at` | string (date-time) or null | no |  | When the account stops working (RFC 3339). Left out: never. expires_in_minutes is the login link's expiry, not this. |
| `display_name` | string | yes | 1 to 80 characters |  |
| `expires_in_minutes` | integer or null | no | 0 to 525600 | 0 never expires. Default auth.login_token_ttl_seconds for a link that works once, auth.multi_use_login_token_ttl_seconds otherwise. |
| `kind` | string | no | one of `person`, `service`; default `person` | person, the default. service is refused (403 service_account): a service account is made by Connect on the owner's API keys screen. |
| `max_uses` | integer or null | no | 0 to 1000 | Sign-ins the link allows: 1-1000, or 0 for unlimited. Default 1. |
| `role` | string | yes | one of `admin`, `user`, `viewer` |  |

## admin_create_view_link

A link that shows the account to whoever opens it, read-only, with no sign-in: what the person sees, minus their sign-in settings. It lasts 7 days and any number of visits unless you say otherwise. The owner rule applies; an owner seat and a service account have none. The path is shown only now.

|  |  |
|---|---|
| Route | [`POST /api/admin/users/{user_id}/view-links`](api.md#post-apiadminusersuser_idview-links) |
| Read only | no |
| Destructive | no |

**Arguments**

| Field | Type | Required | Limits | Description |
|---|---|---|---|---|
| `auto_open` | boolean | no |  | Open the view as soon as the link is visited, without the visitor pressing Open view. Needs max_uses 0 (unlimited). Default false. |
| `expires_in_minutes` | integer or null | no | 0 to 525600 | 0 never expires. Default 10080 (7 days). |
| `label` | string | no | at most 80 characters | What the link is for, shown in the list of links. At most 80 characters. |
| `max_uses` | integer or null | no | 0 to 1000 | Visits the link allows: 1-1000, or 0 (the default) for unlimited. |
| `show_banner` | boolean | no |  | Show the visitor a banner saying whose account this is, read-only, with a Stop viewing button. Default false: the view is read-only either way, with nothing saying so. |
| `user_id` | integer | yes | at least 1 | The account's id, from GET /api/admin/users (admin_list_users over MCP). |

## admin_delete_invite_link

Take an invite link off the list and stop it working. The accounts it made stay. admin_restore_invite_link undoes it for a few minutes.

|  |  |
|---|---|
| Route | [`POST /api/admin/invite-links/{link_id}/delete`](api.md#post-apiadmininvite-linkslink_iddelete) |
| Read only | no |
| Destructive | yes |

**Arguments**

| Field | Type | Required | Limits | Description |
|---|---|---|---|---|
| `link_id` | string | yes |  | The link's id, from GET /api/admin/invite-links (admin_list_invite_links over MCP). |

## admin_delete_invite_link_bulk

Runs admin_delete_invite_link once per item: items holds each call's arguments, shared the arguments they have in common (an item's own win). In order; one failing does not stop the rest, and the reply says how each went. At most 100 items.

|  |  |
|---|---|
| Route | [`POST /api/bulk/admin/invite-links/delete`](api.md#post-apibulkadmininvite-linksdelete) |
| Read only | no |
| Destructive | yes |

**Arguments**

| Field | Type | Required | Limits | Description |
|---|---|---|---|---|
| `items` | array of object | yes |  | One entry per thing to change: its id, and any field that differs from shared. |
| `items[].link_id` | string | yes |  | The link's id, from GET /api/admin/invite-links (admin_list_invite_links over MCP). |
| `shared` | object | no |  | Fields every item gets, unless the item sets its own. |

## admin_delete_mirror

The mirror stops. Its copies stay, as ordinary records of the account they are in, unless remove_copies is true.

|  |  |
|---|---|
| Route | [`POST /api/admin/mirrors/{mirror_id}/delete`](api.md#post-apiadminmirrorsmirror_iddelete) |
| Read only | no |
| Destructive | yes |

**Arguments**

| Field | Type | Required | Limits | Description |
|---|---|---|---|---|
| `mirror_id` | integer | yes | at least 1 | The mirror's id, from GET /api/admin/mirrors (admin_list_mirrors over MCP). |
| `remove_copies` | boolean | no |  | Delete the copies the mirror made too. Without it they stay, as ordinary records of the account they are in. |

## admin_delete_user

Remove an account for good, with its sessions, login link and API keys. Cannot be undone: admin_set_user_disabled is the reversible version. Only the owner deletes an admin; nobody deletes the owner or themselves.

|  |  |
|---|---|
| Route | [`POST /api/admin/users/{user_id}/delete`](api.md#post-apiadminusersuser_iddelete) |
| Read only | no |
| Destructive | yes |

**Arguments**

| Field | Type | Required | Limits | Description |
|---|---|---|---|---|
| `moved` | boolean | no |  | true once the account moved to another instance and the import there answered: each kind of record then removes here what the move took along (AUTH-89). |
| `user_id` | integer | yes | at least 1 | The account's id, from GET /api/admin/users (admin_list_users over MCP). |

## admin_delete_user_bulk

Runs admin_delete_user once per item: items holds each call's arguments, shared the arguments they have in common (an item's own win). In order; one failing does not stop the rest, and the reply says how each went. At most 100 items.

|  |  |
|---|---|
| Route | [`POST /api/bulk/admin/users/delete`](api.md#post-apibulkadminusersdelete) |
| Read only | no |
| Destructive | yes |

**Arguments**

| Field | Type | Required | Limits | Description |
|---|---|---|---|---|
| `items` | array of object | yes |  | One entry per thing to change: its id, and any field that differs from shared. |
| `items[].moved` | boolean | no |  | true once the account moved to another instance and the import there answered: each kind of record then removes here what the move took along (AUTH-89). |
| `items[].user_id` | integer | yes | at least 1 | The account's id, from GET /api/admin/users (admin_list_users over MCP). |
| `shared` | object | no |  | Fields every item gets, unless the item sets its own. |
| `shared.moved` | boolean | no |  | true once the account moved to another instance and the import there answered: each kind of record then removes here what the move took along (AUTH-89). |

## admin_get_theme_defaults

The theme list everyone without their own list sees. themes is null while the built-in ones apply.

|  |  |
|---|---|
| Route | [`GET /api/admin/theme-defaults`](api.md#get-apiadmintheme-defaults) |
| Read only | yes |
| Destructive | no |

**Arguments**

| Field | Type | Required | Limits | Description |
|---|---|---|---|---|

## admin_list_files

Every account's files, a page at a time, with whose each one is (user_id, user_name). next is the offset of the following page, or null on the last one.

|  |  |
|---|---|
| Route | [`GET /api/admin/files`](api.md#get-apiadminfiles) |
| Read only | yes |
| Destructive | no |

**Arguments**

| Field | Type | Required | Limits | Description |
|---|---|---|---|---|
| `dir` | string | no | one of `asc`, `desc` | Default asc. |
| `limit` | integer | no | 1 to 1000; default `200` | Rows to return. Default 200. |
| `offset` | integer | no | at least 0 | Rows to skip: the next value of the previous page. |
| `q` | string | no |  | Keep files whose name or owner contains this, in any case. |
| `sort` | string | no | one of `name`, `user_name`, `size`, `created_at` | Field to sort the whole list by. Rows without it go last. |

## admin_list_invite_links

Group invite links, a page at a time: label, places used and left, expiry, and whether each still works. The links themselves are never shown again after creation. next is the offset of the following page, or null on the last one.

|  |  |
|---|---|
| Route | [`GET /api/admin/invite-links`](api.md#get-apiadmininvite-links) |
| Read only | yes |
| Destructive | no |

**Arguments**

| Field | Type | Required | Limits | Description |
|---|---|---|---|---|
| `dir` | string | no | one of `asc`, `desc` | Default asc. |
| `limit` | integer | no | 1 to 1000; default `200` | Rows to return. Default 200. |
| `offset` | integer | no | at least 0 | Rows to skip: the next value of the previous page. |
| `q` | string | no |  | Keep links whose label or maker contains this, in any case. |
| `sort` | string | no | one of `label`, `used`, `expires_at` | Field to sort the whole list by. Rows without it go last. |

## admin_list_mirrors

Every mirror, or with user_id only those that account is on, with each one's last sync, its report and any error.

|  |  |
|---|---|
| Route | [`GET /api/admin/mirrors`](api.md#get-apiadminmirrors) |
| Read only | yes |
| Destructive | no |

**Arguments**

| Field | Type | Required | Limits | Description |
|---|---|---|---|---|
| `user_id` | integer | no | at least 0 | Only the mirrors this account is on, either side. |

## admin_list_user_sessions

Where an account is signed in: every session, with when it started and was last seen. Addresses are shown to the owner and service accounts only. Nobody sees the owner's, and only the owner sees another admin's.

|  |  |
|---|---|
| Route | [`GET /api/admin/users/{user_id}/sessions`](api.md#get-apiadminusersuser_idsessions) |
| Read only | yes |
| Destructive | no |

**Arguments**

| Field | Type | Required | Limits | Description |
|---|---|---|---|---|
| `limit` | integer | no | 1 to 1000; default `200` | Rows to return. Default 200. |
| `offset` | integer | no | at least 0 | Rows to skip: the next value of the previous page. |
| `user_id` | integer | yes | at least 1 | The account's id, from GET /api/admin/users (admin_list_users over MCP). |

## admin_list_users

Accounts, a page at a time, including disabled ones, with each one's role and which is the owner. next is the offset of the following page, or null on the last one.

|  |  |
|---|---|
| Route | [`GET /api/admin/users`](api.md#get-apiadminusers) |
| Read only | yes |
| Destructive | no |

**Arguments**

| Field | Type | Required | Limits | Description |
|---|---|---|---|---|
| `dir` | string | no | one of `asc`, `desc` | Default asc. |
| `limit` | integer | no | 1 to 1000; default `200` | Rows to return. Default 200. |
| `offset` | integer | no | at least 0 | Rows to skip: the next value of the previous page. |
| `q` | string | no |  | Keep accounts whose name or username contains this, in any case. |
| `sort` | string | no | one of `display_name`, `role`, `disabled`, `created_at` | Field to sort the whole list by. Rows without it go last. |

## admin_list_view_links

The account's view links, newest first, with what each allows and whether it still opens the account. Revoked and expired ones stay listed for 30 days.

|  |  |
|---|---|
| Route | [`GET /api/admin/users/{user_id}/view-links`](api.md#get-apiadminusersuser_idview-links) |
| Read only | yes |
| Destructive | no |

**Arguments**

| Field | Type | Required | Limits | Description |
|---|---|---|---|---|
| `user_id` | integer | yes | at least 1 | The account's id, from GET /api/admin/users (admin_list_users over MCP). |

## admin_reissue_login

For someone who lost their device or their link: a fresh login link for their account. Answers with login_url (open it to sign in; it works once unless max_uses says otherwise), expires_at and max_uses. Any older link the account could still use stops working; its signed-in devices stay signed in. Revoking or deleting this API key voids the link while it is unused, and signs out every device it signed in.

|  |  |
|---|---|
| Route | [`POST /api/admin/users/{user_id}/reissue-login`](api.md#post-apiadminusersuser_idreissue-login) |
| Read only | no |
| Destructive | no |

**Arguments**

| Field | Type | Required | Limits | Description |
|---|---|---|---|---|
| `expires_in_minutes` | integer or null | no | 0 to 525600 | 0 never expires. Default auth.login_token_ttl_seconds for a link that works once, auth.multi_use_login_token_ttl_seconds otherwise. |
| `max_uses` | integer or null | no | 0 to 1000 | Sign-ins the link allows: 1-1000, or 0 for unlimited. Default 1. |
| `user_id` | integer | yes | at least 1 | The account's id, from GET /api/admin/users (admin_list_users over MCP). |

## admin_rename_invite_link

Change the label people see on an invite link's join page (1-80 characters). expect, when given, is the label you think it has now.

|  |  |
|---|---|
| Route | [`POST /api/admin/invite-links/{link_id}/rename`](api.md#post-apiadmininvite-linkslink_idrename) |
| Read only | no |
| Destructive | no |

**Arguments**

| Field | Type | Required | Limits | Description |
|---|---|---|---|---|
| `expect` | string or null | no |  | The label you think it has. Answers 409 if it has another. |
| `label` | string | yes | 1 to 80 characters | 1-80 characters. |
| `link_id` | string | yes |  | The link's id, from GET /api/admin/invite-links (admin_list_invite_links over MCP). |

## admin_rename_user

Change another account's display name (1-80 characters). Only the owner, or an instance admin, renames an admin. expect, when given, is the name you think it has now; if it changed meanwhile the rename is refused with the current name.

|  |  |
|---|---|
| Route | [`POST /api/admin/users/{user_id}/rename`](api.md#post-apiadminusersuser_idrename) |
| Read only | no |
| Destructive | no |

**Arguments**

| Field | Type | Required | Limits | Description |
|---|---|---|---|---|
| `display_name` | string | yes | 1 to 80 characters | 1-80 characters. |
| `expect` | string or null | no |  | The name you think they have. Answers 409 if it is another. |
| `user_id` | integer | yes | at least 1 | The account's id, from GET /api/admin/users (admin_list_users over MCP). |

## admin_reset_two_factor

For someone who lost both their phone and their recovery codes: switches their two-factor sign-in off so a login link lets them in again. Only the owner resets an admin's; the owner's is reset from a shell.

|  |  |
|---|---|
| Route | [`POST /api/admin/users/{user_id}/reset-two-factor`](api.md#post-apiadminusersuser_idreset-two-factor) |
| Read only | no |
| Destructive | yes |

**Arguments**

| Field | Type | Required | Limits | Description |
|---|---|---|---|---|
| `user_id` | integer | yes | at least 1 | The account's id, from GET /api/admin/users (admin_list_users over MCP). |

## admin_reset_two_factor_bulk

Runs admin_reset_two_factor once per item: items holds each call's arguments, shared the arguments they have in common (an item's own win). In order; one failing does not stop the rest, and the reply says how each went. At most 100 items.

|  |  |
|---|---|
| Route | [`POST /api/bulk/admin/users/reset-two-factor`](api.md#post-apibulkadminusersreset-two-factor) |
| Read only | no |
| Destructive | yes |

**Arguments**

| Field | Type | Required | Limits | Description |
|---|---|---|---|---|
| `items` | array of object | yes |  | One entry per thing to change: its id, and any field that differs from shared. |
| `items[].user_id` | integer | yes | at least 1 | The account's id, from GET /api/admin/users (admin_list_users over MCP). |
| `shared` | object | no |  | Fields every item gets, unless the item sets its own. |

## admin_restore_invite_link

Bring back an invite link deleted in the last few minutes, working as before. The link then counts as this key's: revoking the key switches it off.

|  |  |
|---|---|
| Route | [`POST /api/admin/invite-links/{link_id}/restore`](api.md#post-apiadmininvite-linkslink_idrestore) |
| Read only | no |
| Destructive | no |

**Arguments**

| Field | Type | Required | Limits | Description |
|---|---|---|---|---|
| `link_id` | string | yes |  | The link's id, from GET /api/admin/invite-links (admin_list_invite_links over MCP). |

## admin_restore_invite_link_bulk

Runs admin_restore_invite_link once per item: items holds each call's arguments, shared the arguments they have in common (an item's own win). In order; one failing does not stop the rest, and the reply says how each went. At most 100 items.

|  |  |
|---|---|
| Route | [`POST /api/bulk/admin/invite-links/restore`](api.md#post-apibulkadmininvite-linksrestore) |
| Read only | no |
| Destructive | no |

**Arguments**

| Field | Type | Required | Limits | Description |
|---|---|---|---|---|
| `items` | array of object | yes |  | One entry per thing to change: its id, and any field that differs from shared. |
| `items[].link_id` | string | yes |  | The link's id, from GET /api/admin/invite-links (admin_list_invite_links over MCP). |
| `shared` | object | no |  | Fields every item gets, unless the item sets its own. |

## admin_revoke_access

For an account that may be compromised: ends every session and voids its live login link and every API key it holds, at once. The account stays enabled; admin_reissue_login lets its owner back in. The owner and your own account cannot be revoked.

|  |  |
|---|---|
| Route | [`POST /api/admin/users/{user_id}/revoke-access`](api.md#post-apiadminusersuser_idrevoke-access) |
| Read only | no |
| Destructive | yes |

**Arguments**

| Field | Type | Required | Limits | Description |
|---|---|---|---|---|
| `user_id` | integer | yes | at least 1 | The account's id, from GET /api/admin/users (admin_list_users over MCP). |

## admin_revoke_access_bulk

Runs admin_revoke_access once per item: items holds each call's arguments, shared the arguments they have in common (an item's own win). In order; one failing does not stop the rest, and the reply says how each went. At most 100 items.

|  |  |
|---|---|
| Route | [`POST /api/bulk/admin/users/revoke-access`](api.md#post-apibulkadminusersrevoke-access) |
| Read only | no |
| Destructive | yes |

**Arguments**

| Field | Type | Required | Limits | Description |
|---|---|---|---|---|
| `items` | array of object | yes |  | One entry per thing to change: its id, and any field that differs from shared. |
| `items[].user_id` | integer | yes | at least 1 | The account's id, from GET /api/admin/users (admin_list_users over MCP). |
| `shared` | object | no |  | Fields every item gets, unless the item sets its own. |

## admin_revoke_invite_link

Stop an invite link from letting anyone else join or sign in through it. Accounts it already made keep working. Cannot be switched back on.

|  |  |
|---|---|
| Route | [`POST /api/admin/invite-links/{link_id}/revoke`](api.md#post-apiadmininvite-linkslink_idrevoke) |
| Read only | no |
| Destructive | yes |

**Arguments**

| Field | Type | Required | Limits | Description |
|---|---|---|---|---|
| `link_id` | string | yes |  | The link's id, from GET /api/admin/invite-links (admin_list_invite_links over MCP). |

## admin_revoke_invite_link_bulk

Runs admin_revoke_invite_link once per item: items holds each call's arguments, shared the arguments they have in common (an item's own win). In order; one failing does not stop the rest, and the reply says how each went. At most 100 items.

|  |  |
|---|---|
| Route | [`POST /api/bulk/admin/invite-links/revoke`](api.md#post-apibulkadmininvite-linksrevoke) |
| Read only | no |
| Destructive | yes |

**Arguments**

| Field | Type | Required | Limits | Description |
|---|---|---|---|---|
| `items` | array of object | yes |  | One entry per thing to change: its id, and any field that differs from shared. |
| `items[].link_id` | string | yes |  | The link's id, from GET /api/admin/invite-links (admin_list_invite_links over MCP). |
| `shared` | object | no |  | Fields every item gets, unless the item sets its own. |

## admin_revoke_user_session

End one of an account's sessions, rather than all of them with admin_revoke_access.

|  |  |
|---|---|
| Route | [`POST /api/admin/users/{user_id}/sessions/{session_id}/revoke`](api.md#post-apiadminusersuser_idsessionssession_idrevoke) |
| Read only | no |
| Destructive | yes |

**Arguments**

| Field | Type | Required | Limits | Description |
|---|---|---|---|---|
| `session_id` | string | yes |  | The device's id, from GET /api/account/sessions or GET /api/admin/users/{user_id}/sessions (list_my_sessions or admin_list_user_sessions over MCP). |
| `user_id` | integer | yes | at least 1 | The account's id, from GET /api/admin/users (admin_list_users over MCP). |

## admin_revoke_user_session_bulk

Runs admin_revoke_user_session once per item: items holds each call's arguments, shared the arguments they have in common (an item's own win). In order; one failing does not stop the rest, and the reply says how each went. At most 100 items.

|  |  |
|---|---|
| Route | [`POST /api/bulk/admin/users/sessions/revoke`](api.md#post-apibulkadminuserssessionsrevoke) |
| Read only | no |
| Destructive | yes |

**Arguments**

| Field | Type | Required | Limits | Description |
|---|---|---|---|---|
| `items` | array of object | yes |  | One entry per thing to change: its id, and any field that differs from shared. |
| `items[].session_id` | string | yes |  | The device's id, from GET /api/account/sessions or GET /api/admin/users/{user_id}/sessions (list_my_sessions or admin_list_user_sessions over MCP). |
| `items[].user_id` | integer | yes | at least 1 | The account's id, from GET /api/admin/users (admin_list_users over MCP). |
| `shared` | object | no |  | Fields every item gets, unless the item sets its own. |

## admin_revoke_view_link

The link stops working, and every view it has open ends. The owner rule applies.

|  |  |
|---|---|
| Route | [`POST /api/admin/users/{user_id}/view-links/{link_id}/revoke`](api.md#post-apiadminusersuser_idview-linkslink_idrevoke) |
| Read only | no |
| Destructive | yes |

**Arguments**

| Field | Type | Required | Limits | Description |
|---|---|---|---|---|
| `link_id` | string | yes | 1 to 64 characters | The link's id, from the list of the account's view links. |
| `user_id` | integer | yes | at least 1 | The account's id, from GET /api/admin/users (admin_list_users over MCP). |

## admin_set_invite_link_limits

Set how many people the link may take in (never fewer than have joined) and, when days is given, a new expiry counted from now. The link then counts as this key's: revoking the key switches it off.

|  |  |
|---|---|
| Route | [`POST /api/admin/invite-links/{link_id}/limits`](api.md#post-apiadmininvite-linkslink_idlimits) |
| Read only | no |
| Destructive | no |

**Arguments**

| Field | Type | Required | Limits | Description |
|---|---|---|---|---|
| `days` | integer or null | no | 1 to 365 | Counted from now. Leave out to keep the expiry. |
| `link_id` | string | yes |  | The link's id, from GET /api/admin/invite-links (admin_list_invite_links over MCP). |
| `max_uses` | integer | yes | 1 to 1000 | Not fewer than have joined. |

## admin_set_theme_defaults

Replace the theme list everyone without their own list sees, 1 to 40 themes in the Theme schema of the API reference. null puts the built-in themes back.

|  |  |
|---|---|
| Route | [`POST /api/admin/theme-defaults`](api.md#post-apiadmintheme-defaults) |
| Read only | no |
| Destructive | no |

**Arguments**

| Field | Type | Required | Limits | Description |
|---|---|---|---|---|
| `builtins` | integer | no |  | Which built-in themes this list has seen: the highest since in Theme.builtIn (static/js/theme.js) when it was saved. Built-in themes added after that join the list the browser shows. Left out: 0, the first ones. |
| `themes` | array of object or null | no |  | 1 to 40 themes. null goes back to the built-in ones. |
| `themes[].accent` | string | yes |  | The main color: what you can press. |
| `themes[].background` | string | no |  | The page. Left out: the mode's own. |
| `themes[].button` | object or null | no |  | How the theme's buttons look. A choice left out is the default (rounded, normal, raised, normal). |
| `themes[].button.case` | string | no | one of `normal`, `upper` |  |
| `themes[].button.depth` | string | no | one of `flat`, `raised`, `glossy` |  |
| `themes[].button.shape` | string | no | one of `square`, `soft`, `rounded`, `pill` |  |
| `themes[].button.weight` | string | no | one of `normal`, `medium`, `bold` |  |
| `themes[].dark` | object or null | no |  | A light theme's colors for dark mode, kept while it is light. Switching the theme to dark swaps them in. A light theme's light (or a dark theme's dark) is dropped. |
| `themes[].dark.accent` | string | yes |  | The main color: what you can press. |
| `themes[].dark.background` | string | no |  | The page. Left out: the mode's own. |
| `themes[].dark.overrides` | map of string | no |  | Worked-out colors replaced by name: text, accent, accentFg, accentText, second, secondFg, secondText, link, navLink, background, surface, nested, chrome, bar (the bar across the top), barText, info, infoBorder, border, rowOdd and rowEven (alternating table rows), and for each button variant V (Secondary, Success, Danger, Warning, Info, Light, Dark) btnV, btnVFg and btnVText. Leaving one out puts the readable color back. |
| `themes[].dark.second` | string | yes |  | Says where you are: active nav item, headings, info. |
| `themes[].dark.surface` | string | no |  | Cards. Left out: the mode's own. |
| `themes[].id` | string | yes |  | Lower-case letters, digits, - and _, up to 32. |
| `themes[].light` | object or null | no |  | A dark theme's colors for light mode, kept while it is dark. Switching the theme to light swaps them in. |
| `themes[].light.accent` | string | yes |  | The main color: what you can press. |
| `themes[].light.background` | string | no |  | The page. Left out: the mode's own. |
| `themes[].light.overrides` | map of string | no |  | Worked-out colors replaced by name: text, accent, accentFg, accentText, second, secondFg, secondText, link, navLink, background, surface, nested, chrome, bar (the bar across the top), barText, info, infoBorder, border, rowOdd and rowEven (alternating table rows), and for each button variant V (Secondary, Success, Danger, Warning, Info, Light, Dark) btnV, btnVFg and btnVText. Leaving one out puts the readable color back. |
| `themes[].light.second` | string | yes |  | Says where you are: active nav item, headings, info. |
| `themes[].light.surface` | string | no |  | Cards. Left out: the mode's own. |
| `themes[].mode` | string | yes | one of `light`, `dark` |  |
| `themes[].name` | string | yes |  | 1 to 60 characters. |
| `themes[].overrides` | map of string | no |  | Worked-out colors replaced by name: text, accent, accentFg, accentText, second, secondFg, secondText, link, navLink, background, surface, nested, chrome, bar (the bar across the top), barText, info, infoBorder, border, rowOdd and rowEven (alternating table rows), and for each button variant V (Secondary, Success, Danger, Warning, Info, Light, Dark) btnV, btnVFg and btnVText. Leaving one out puts the readable color back. |
| `themes[].second` | string | yes |  | Says where you are: active nav item, headings, info. |
| `themes[].surface` | string | no |  | Cards. Left out: the mode's own. |

## admin_set_user_disabled

Switch an account off (disabled: true) or back on (false). Disabling signs it out everywhere and voids its live login link; its API keys stop working while it is off. Reversible. The owner and your own account cannot be disabled.

|  |  |
|---|---|
| Route | [`POST /api/admin/users/{user_id}/disabled`](api.md#post-apiadminusersuser_iddisabled) |
| Read only | no |
| Destructive | no |

**Arguments**

| Field | Type | Required | Limits | Description |
|---|---|---|---|---|
| `disabled` | boolean | yes |  |  |
| `user_id` | integer | yes | at least 1 | The account's id, from GET /api/admin/users (admin_list_users over MCP). |

## admin_set_user_disabled_bulk

Runs admin_set_user_disabled once per item: items holds each call's arguments, shared the arguments they have in common (an item's own win). In order; one failing does not stop the rest, and the reply says how each went. At most 100 items.

|  |  |
|---|---|
| Route | [`POST /api/bulk/admin/users/disabled`](api.md#post-apibulkadminusersdisabled) |
| Read only | no |
| Destructive | no |

**Arguments**

| Field | Type | Required | Limits | Description |
|---|---|---|---|---|
| `items` | array of object | yes |  | One entry per thing to change: its id, and any field that differs from shared. |
| `items[].disabled` | boolean | no |  |  |
| `items[].user_id` | integer | yes | at least 1 | The account's id, from GET /api/admin/users (admin_list_users over MCP). |
| `shared` | object | no |  | Fields every item gets, unless the item sets its own. |
| `shared.disabled` | boolean | no |  |  |

## admin_set_user_expiry

expires_at is when the account stops working (RFC 3339), or null for never. Once it passes the account counts as disabled: sign-in, its sessions and its keys stop, and housekeeping disables it and revokes its access. A later expiry does not re-enable an account housekeeping already disabled. It must be in the future. The owner's account never expires, nobody sets their own, and only the owner sets an admin's.

|  |  |
|---|---|
| Route | [`POST /api/admin/users/{user_id}/expiry`](api.md#post-apiadminusersuser_idexpiry) |
| Read only | no |
| Destructive | no |

**Arguments**

| Field | Type | Required | Limits | Description |
|---|---|---|---|---|
| `expires_at` | string (date-time) or null | yes |  | When the account stops working (RFC 3339), or null for never. |
| `user_id` | integer | yes | at least 1 | The account's id, from GET /api/admin/users (admin_list_users over MCP). |

## admin_set_user_role

Make an account an admin, an ordinary user, or a viewer, who may read but change nothing. Only the owner takes an admin's rights away; the owner is always an admin, and nobody changes their own role. Becoming an admin ends the account's sessions and live login link. Inside an instance, only the owner makes or unmakes an instance_admin, and an instance_admin may take an admin's rights away.

|  |  |
|---|---|
| Route | [`POST /api/admin/users/{user_id}/role`](api.md#post-apiadminusersuser_idrole) |
| Read only | no |
| Destructive | no |

**Arguments**

| Field | Type | Required | Limits | Description |
|---|---|---|---|---|
| `role` | string | yes | one of `instance_admin`, `admin`, `user`, `viewer` |  |
| `user_id` | integer | yes | at least 1 | The account's id, from GET /api/admin/users (admin_list_users over MCP). |

## admin_set_user_role_bulk

Runs admin_set_user_role once per item: items holds each call's arguments, shared the arguments they have in common (an item's own win). In order; one failing does not stop the rest, and the reply says how each went. At most 100 items.

|  |  |
|---|---|
| Route | [`POST /api/bulk/admin/users/role`](api.md#post-apibulkadminusersrole) |
| Read only | no |
| Destructive | no |

**Arguments**

| Field | Type | Required | Limits | Description |
|---|---|---|---|---|
| `items` | array of object | yes |  | One entry per thing to change: its id, and any field that differs from shared. |
| `items[].role` | string | no | one of `instance_admin`, `admin`, `user`, `viewer` |  |
| `items[].user_id` | integer | yes | at least 1 | The account's id, from GET /api/admin/users (admin_list_users over MCP). |
| `shared` | object | no |  | Fields every item gets, unless the item sets its own. |
| `shared.role` | string | no | one of `instance_admin`, `admin`, `user`, `viewer` |  |

## admin_set_user_theme

Put one theme (the Theme schema) on another account and make it the one it uses. It starts from the list the account sees now (its own, else the defaults, else the built-in ones), replaces the theme with the same id or adds it at the end (at most 40), and saves that as the account's own list. Only the owner does this to an admin, and nobody to the owner.

|  |  |
|---|---|
| Route | [`POST /api/admin/users/{user_id}/theme`](api.md#post-apiadminusersuser_idtheme) |
| Read only | no |
| Destructive | no |

**Arguments**

| Field | Type | Required | Limits | Description |
|---|---|---|---|---|
| `theme` | object | yes |  | The theme to put on the account and make its pick, in the Theme schema. One with the same id replaces it. |
| `theme.accent` | string | yes |  | The main color: what you can press. |
| `theme.background` | string | no |  | The page. Left out: the mode's own. |
| `theme.button` | object or null | no |  | How the theme's buttons look. A choice left out is the default (rounded, normal, raised, normal). |
| `theme.button.case` | string | no | one of `normal`, `upper` |  |
| `theme.button.depth` | string | no | one of `flat`, `raised`, `glossy` |  |
| `theme.button.shape` | string | no | one of `square`, `soft`, `rounded`, `pill` |  |
| `theme.button.weight` | string | no | one of `normal`, `medium`, `bold` |  |
| `theme.dark` | object or null | no |  | A light theme's colors for dark mode, kept while it is light. Switching the theme to dark swaps them in. A light theme's light (or a dark theme's dark) is dropped. |
| `theme.dark.accent` | string | yes |  | The main color: what you can press. |
| `theme.dark.background` | string | no |  | The page. Left out: the mode's own. |
| `theme.dark.overrides` | map of string | no |  | Worked-out colors replaced by name: text, accent, accentFg, accentText, second, secondFg, secondText, link, navLink, background, surface, nested, chrome, bar (the bar across the top), barText, info, infoBorder, border, rowOdd and rowEven (alternating table rows), and for each button variant V (Secondary, Success, Danger, Warning, Info, Light, Dark) btnV, btnVFg and btnVText. Leaving one out puts the readable color back. |
| `theme.dark.second` | string | yes |  | Says where you are: active nav item, headings, info. |
| `theme.dark.surface` | string | no |  | Cards. Left out: the mode's own. |
| `theme.id` | string | yes |  | Lower-case letters, digits, - and _, up to 32. |
| `theme.light` | object or null | no |  | A dark theme's colors for light mode, kept while it is dark. Switching the theme to light swaps them in. |
| `theme.light.accent` | string | yes |  | The main color: what you can press. |
| `theme.light.background` | string | no |  | The page. Left out: the mode's own. |
| `theme.light.overrides` | map of string | no |  | Worked-out colors replaced by name: text, accent, accentFg, accentText, second, secondFg, secondText, link, navLink, background, surface, nested, chrome, bar (the bar across the top), barText, info, infoBorder, border, rowOdd and rowEven (alternating table rows), and for each button variant V (Secondary, Success, Danger, Warning, Info, Light, Dark) btnV, btnVFg and btnVText. Leaving one out puts the readable color back. |
| `theme.light.second` | string | yes |  | Says where you are: active nav item, headings, info. |
| `theme.light.surface` | string | no |  | Cards. Left out: the mode's own. |
| `theme.mode` | string | yes | one of `light`, `dark` |  |
| `theme.name` | string | yes |  | 1 to 60 characters. |
| `theme.overrides` | map of string | no |  | Worked-out colors replaced by name: text, accent, accentFg, accentText, second, secondFg, secondText, link, navLink, background, surface, nested, chrome, bar (the bar across the top), barText, info, infoBorder, border, rowOdd and rowEven (alternating table rows), and for each button variant V (Secondary, Success, Danger, Warning, Info, Light, Dark) btnV, btnVFg and btnVText. Leaving one out puts the readable color back. |
| `theme.second` | string | yes |  | Says where you are: active nav item, headings, info. |
| `theme.surface` | string | no |  | Cards. Left out: the mode's own. |
| `user_id` | integer | yes | at least 1 | The account's id, from GET /api/admin/users (admin_list_users over MCP). |

## admin_storage

How many bytes everyone's files use together, and this instance's storage limit (0 for none).

|  |  |
|---|---|
| Route | [`GET /api/admin/storage`](api.md#get-apiadminstorage) |
| Read only | yes |
| Destructive | no |

**Arguments**

| Field | Type | Required | Limits | Description |
|---|---|---|---|---|

## admin_switch_on_invite_link

Undo admin_revoke_invite_link: anyone still holding the link can use it again. The link then counts as this key's: revoking the key switches it off.

|  |  |
|---|---|
| Route | [`POST /api/admin/invite-links/{link_id}/switch-on`](api.md#post-apiadmininvite-linkslink_idswitch-on) |
| Read only | no |
| Destructive | no |

**Arguments**

| Field | Type | Required | Limits | Description |
|---|---|---|---|---|
| `link_id` | string | yes |  | The link's id, from GET /api/admin/invite-links (admin_list_invite_links over MCP). |

## admin_switch_on_invite_link_bulk

Runs admin_switch_on_invite_link once per item: items holds each call's arguments, shared the arguments they have in common (an item's own win). In order; one failing does not stop the rest, and the reply says how each went. At most 100 items.

|  |  |
|---|---|
| Route | [`POST /api/bulk/admin/invite-links/switch-on`](api.md#post-apibulkadmininvite-linksswitch-on) |
| Read only | no |
| Destructive | no |

**Arguments**

| Field | Type | Required | Limits | Description |
|---|---|---|---|---|
| `items` | array of object | yes |  | One entry per thing to change: its id, and any field that differs from shared. |
| `items[].link_id` | string | yes |  | The link's id, from GET /api/admin/invite-links (admin_list_invite_links over MCP). |
| `shared` | object | no |  | Fields every item gets, unless the item sets its own. |

## admin_sync_mirror

Runs the mirror's sync now and answers with it; the sync also runs on its own every 30 seconds or so.

|  |  |
|---|---|
| Route | [`POST /api/admin/mirrors/{mirror_id}/sync`](api.md#post-apiadminmirrorsmirror_idsync) |
| Read only | no |
| Destructive | no |

**Arguments**

| Field | Type | Required | Limits | Description |
|---|---|---|---|---|
| `mirror_id` | integer | yes | at least 1 | The mirror's id, from GET /api/admin/mirrors (admin_list_mirrors over MCP). |

## cancel_my_login_link

Void your account's live login link without making a new one. Devices it already signed in stay signed in. Answers with removed: 0 or 1.

|  |  |
|---|---|
| Route | [`POST /api/account/login-link/cancel`](api.md#post-apiaccountlogin-linkcancel) |
| Read only | no |
| Destructive | yes |

**Arguments**

| Field | Type | Required | Limits | Description |
|---|---|---|---|---|

## create_my_login_link

A link that signs your own account in on a browser or another device. An API key may ask only if your account let it, from a browser session (POST /api/keys/{key_id}/sign-in); its link works once, for at most 15 minutes. Only works if this key was allowed to make sign-in links, on the API keys card. Answers with login_url (open it to sign in; it works once, for at most 15 minutes), expires_at and max_uses. Any older link the account could still use stops working; its signed-in devices stay signed in. Revoking or deleting this API key voids the link while it is unused, and signs out every device it signed in.

|  |  |
|---|---|
| Route | [`POST /api/account/login-link`](api.md#post-apiaccountlogin-link) |
| Read only | no |
| Destructive | no |

**Arguments**

| Field | Type | Required | Limits | Description |
|---|---|---|---|---|
| `expires_in_minutes` | integer or null | no | 0 to 525600 | 0 never expires. Default auth.login_token_ttl_seconds for a link that works once, auth.multi_use_login_token_ttl_seconds otherwise. |
| `max_uses` | integer or null | no | 0 to 1000 | Sign-ins the link allows: 1-1000, or 0 for unlimited. Default 1. |

## files_delete

Move one of your files to the bin. It can be restored for ten minutes; after that it is gone. files_restore brings it back.

|  |  |
|---|---|
| Route | [`POST /api/files/{file_id}/delete`](api.md#post-apifilesfile_iddelete) |
| Read only | no |
| Destructive | yes |

**Arguments**

| Field | Type | Required | Limits | Description |
|---|---|---|---|---|
| `file_id` | string | yes |  | The file's id, from GET /api/files (files_list over MCP). |

## files_delete_bulk

Runs files_delete once per item: items holds each call's arguments, shared the arguments they have in common (an item's own win). In order; one failing does not stop the rest, and the reply says how each went. At most 100 items.

|  |  |
|---|---|
| Route | [`POST /api/bulk/files/delete`](api.md#post-apibulkfilesdelete) |
| Read only | no |
| Destructive | yes |

**Arguments**

| Field | Type | Required | Limits | Description |
|---|---|---|---|---|
| `items` | array of object | yes |  | One entry per thing to change: its id, and any field that differs from shared. |
| `items[].file_id` | string | yes |  | The file's id, from GET /api/files (files_list over MCP). |
| `shared` | object | no |  | Fields every item gets, unless the item sets its own. |

## files_download_url

The address of one of your files. GET it over HTTP with the same Authorization: Bearer header this MCP connection uses; the bytes do not come through MCP.

|  |  |
|---|---|
| Route | [`GET /api/files/{file_id}/download`](api.md#get-apifilesfile_iddownload) |
| Read only | yes |
| Destructive | no |

**Arguments**

| Field | Type | Required | Limits | Description |
|---|---|---|---|---|
| `file_id` | string | yes |  | The file's id, from GET /api/files (files_list over MCP). |

## files_finish_upload

Seal an upload once every piece has arrived; the file is then ready to download. Asked again, it answers the same. If pieces are missing it says how many arrived (received).

|  |  |
|---|---|
| Route | [`POST /api/files/{file_id}/finish`](api.md#post-apifilesfile_idfinish) |
| Read only | no |
| Destructive | no |

**Arguments**

| Field | Type | Required | Limits | Description |
|---|---|---|---|---|
| `file_id` | string | yes |  | The file's id, from GET /api/files (files_list over MCP). |

## files_get

One file: its details, and for an unfinished upload how many pieces have arrived (received), which is where to resume.

|  |  |
|---|---|
| Route | [`GET /api/files/{file_id}`](api.md#get-apifilesfile_id) |
| Read only | yes |
| Destructive | no |

**Arguments**

| Field | Type | Required | Limits | Description |
|---|---|---|---|---|
| `file_id` | string | yes |  | The file's id, from GET /api/files (files_list over MCP). |

## files_list

Your uploaded files, a page at a time: id, name, type, size, state (always ready: a file still uploading is not listed) and when. next is the offset of the following page, or null on the last one.

|  |  |
|---|---|
| Route | [`GET /api/files`](api.md#get-apifiles) |
| Read only | yes |
| Destructive | no |

**Arguments**

| Field | Type | Required | Limits | Description |
|---|---|---|---|---|
| `dir` | string | no | one of `asc`, `desc` | Default asc. |
| `limit` | integer | no | 1 to 1000; default `200` | Rows to return. Default 200. |
| `offset` | integer | no | at least 0 | Rows to skip: the next value of the previous page. |
| `q` | string | no |  | Keep files whose name contains this, in any case. |
| `sort` | string | no | one of `name`, `size`, `created_at` | Field to sort the whole list by. Rows without it go last. |

## files_rename

Give one of your files a new name. expect, when given, is the name you think it has now; a rename made meanwhile is refused with the current name.

|  |  |
|---|---|
| Route | [`POST /api/files/{file_id}/rename`](api.md#post-apifilesfile_idrename) |
| Read only | no |
| Destructive | no |

**Arguments**

| Field | Type | Required | Limits | Description |
|---|---|---|---|---|
| `expect` | string or null | no |  | The name you think it has. Answers 409 if it has another. |
| `file_id` | string | yes |  | The file's id, from GET /api/files (files_list over MCP). |
| `name` | string | yes |  | Cleaned like an upload's name. 1-255 bytes. |

## files_restore

Bring back a file you deleted, while it is still in the bin and your storage quota has room.

|  |  |
|---|---|
| Route | [`POST /api/files/{file_id}/restore`](api.md#post-apifilesfile_idrestore) |
| Read only | no |
| Destructive | no |

**Arguments**

| Field | Type | Required | Limits | Description |
|---|---|---|---|---|
| `file_id` | string | yes |  | The file's id, from GET /api/files (files_list over MCP). |

## files_restore_bulk

Runs files_restore once per item: items holds each call's arguments, shared the arguments they have in common (an item's own win). In order; one failing does not stop the rest, and the reply says how each went. At most 100 items.

|  |  |
|---|---|
| Route | [`POST /api/bulk/files/restore`](api.md#post-apibulkfilesrestore) |
| Read only | no |
| Destructive | no |

**Arguments**

| Field | Type | Required | Limits | Description |
|---|---|---|---|---|
| `items` | array of object | yes |  | One entry per thing to change: its id, and any field that differs from shared. |
| `items[].file_id` | string | yes |  | The file's id, from GET /api/files (files_list over MCP). |
| `shared` | object | no |  | Fields every item gets, unless the item sets its own. |

## files_start_upload

Reserve room for a file and get where to send it. The bytes do not go through MCP: POST each piece of chunk_bytes bytes (the last may be shorter), in order from index 0, as the raw body (Content-Type: application/octet-stream) to chunk_url with {index} filled in and the same Authorization: Bearer header this MCP connection uses. curl is a shell recipe that does all of it. Then call files_finish_upload.

|  |  |
|---|---|
| Route | [`POST /api/files`](api.md#post-apifiles) |
| Read only | no |
| Destructive | no |

**Arguments**

| Field | Type | Required | Limits | Description |
|---|---|---|---|---|
| `name` | string | yes |  |  |
| `size` | integer | yes | at least 0 |  |
| `type` | string | no |  | Shown in the list. Downloads are always application/octet-stream. |

## kit_items_add

Add an item to a kit, with what is there now. Leave expires_on null rather than guess a date: the item is then listed as missing one. For many at once, use the import.

|  |  |
|---|---|
| Route | [`POST /api/kits/{kit_id}/items`](api.md#post-apikitskit_iditems) |
| Read only | no |
| Destructive | no |

**Arguments**

| Field | Type | Required | Limits | Description |
|---|---|---|---|---|
| `asin` | string | no | at most 20 characters | Its Amazon product number. |
| `category` | string | no | at most 60 characters |  |
| `image` | string | no |  | The store's id for its picture, as in the picture's address: 71K8Q+pPgWL at Amazon, <36 characters>.<32 characters>.jpeg at Walmart, GUEST_<36 characters> at Target, costco_<36 characters> for Costco. Empty: looked up by asin. |
| `kit_id` | string | yes |  | The kit's id. |
| `lead_days` | integer | no | 0 to 365 | Days from ordering to having it. |
| `lots` | array of object | no |  | What is there now. Two boxes with different dates are two lots. |
| `lots[].expires_on` | string or null | no |  | The date printed on it, good through that day. null when it has none, or it is not known yet. |
| `lots[].qty` | number | yes | at most 100000 |  |
| `manual_rate` | object or null | no |  | How fast it is used. null: learned from what was used. |
| `manual_rate.days` | integer | yes | 1 to 3650 | How many days that much lasts. |
| `manual_rate.qty` | number | yes | at most 100000 |  |
| `name` | string | yes | 1 to 160 characters |  |
| `never_expires` | boolean | no |  | It has no date and needs none, such as scissors. |
| `notes` | string | no | at most 1000 characters |  |
| `pack_size` | number | no | at most 100000 | How many come in one pack; what to buy is rounded up to whole packs. |
| `price` | number or null | no | 0 to 1000000 | What one pack cost. |
| `reorder_at` | number or null | no | 0 to 100000 | Buy more at this many or fewer. null: half of target_qty, rounded down. |
| `shelf_months` | integer or null | no | 1 to 600 | How long one usually keeps, in months. Only a hint beside the date field. |
| `target_qty` | number | no | 0 to 100000 | How many the kit should hold. 0 with no reorder_at: only kept track of, never on the reorder list. |
| `unit` | string | no | at most 30 characters | What one is: box, pair, bottle. |
| `url` | string | no | at most 2000 characters | Where to buy it again. |

## kit_items_copy

Put a copy of an item in another kit and leave the original where it is. The copy has its own id and an empty history. To take the item out of this kit, use move.

|  |  |
|---|---|
| Route | [`POST /api/kits/{kit_id}/items/{item_id}/copy`](api.md#post-apikitskit_iditemsitem_idcopy) |
| Read only | no |
| Destructive | no |

**Arguments**

| Field | Type | Required | Limits | Description |
|---|---|---|---|---|
| `item_id` | string | yes |  | The item's id, in that kit. |
| `kit_id` | string | yes |  | The kit's id. |
| `to_kit_id` | string | yes |  | The kit to put the copy in. You need edit access to it. |
| `with_stock` | boolean | no |  | Copy the quantities and dates too. false: the copy starts with none in stock. |

## kit_items_count

Say what is really there: quantities and dates replace the listed ones. Also how a missing date is filled in. It does not count as use.

|  |  |
|---|---|
| Route | [`POST /api/kits/{kit_id}/items/{item_id}/count`](api.md#post-apikitskit_iditemsitem_idcount) |
| Read only | no |
| Destructive | no |

**Arguments**

| Field | Type | Required | Limits | Description |
|---|---|---|---|---|
| `item_id` | string | yes |  | The item's id, in that kit. |
| `kit_id` | string | yes |  | The kit's id. |
| `lots` | array of object | yes |  | Everything that is there, replacing what was listed. Empty: none. |
| `lots[].expires_on` | string or null | no |  | The date printed on it, good through that day. null when it has none, or it is not known yet. |
| `lots[].qty` | number | yes | at most 100000 |  |

## kit_items_count_bulk

Runs kit_items_count once per item: items holds each call's arguments, shared the arguments they have in common (an item's own win). In order; one failing does not stop the rest, and the reply says how each went. At most 100 items.

|  |  |
|---|---|
| Route | [`POST /api/bulk/kits/items/count`](api.md#post-apibulkkitsitemscount) |
| Read only | no |
| Destructive | no |

**Arguments**

| Field | Type | Required | Limits | Description |
|---|---|---|---|---|
| `items` | array of object | yes |  | One entry per thing to change: its id, and any field that differs from shared. |
| `items[].item_id` | string | yes |  | The item's id, in that kit. |
| `items[].kit_id` | string | yes |  | The kit's id. |
| `items[].lots` | array of object | no |  | Everything that is there, replacing what was listed. Empty: none. |
| `items[].lots[].expires_on` | string or null | no |  | The date printed on it, good through that day. null when it has none, or it is not known yet. |
| `items[].lots[].qty` | number | yes | at most 100000 |  |
| `shared` | object | no |  | Fields every item gets, unless the item sets its own. |
| `shared.lots` | array of object | no |  | Everything that is there, replacing what was listed. Empty: none. |
| `shared.lots[].expires_on` | string or null | no |  | The date printed on it, good through that day. null when it has none, or it is not known yet. |
| `shared.lots[].qty` | number | yes | at most 100000 |  |

## kit_items_delete

Take an item off the kit's list, with its history. It can be restored for 10 minutes. To throw out expired stock and keep the item, use discard.

|  |  |
|---|---|
| Route | [`POST /api/kits/{kit_id}/items/{item_id}/delete`](api.md#post-apikitskit_iditemsitem_iddelete) |
| Read only | no |
| Destructive | yes |

**Arguments**

| Field | Type | Required | Limits | Description |
|---|---|---|---|---|
| `item_id` | string | yes |  | The item's id, in that kit. |
| `kit_id` | string | yes |  | The kit's id. |

## kit_items_delete_bulk

Runs kit_items_delete once per item: items holds each call's arguments, shared the arguments they have in common (an item's own win). In order; one failing does not stop the rest, and the reply says how each went. At most 100 items.

|  |  |
|---|---|
| Route | [`POST /api/bulk/kits/items/delete`](api.md#post-apibulkkitsitemsdelete) |
| Read only | no |
| Destructive | yes |

**Arguments**

| Field | Type | Required | Limits | Description |
|---|---|---|---|---|
| `items` | array of object | yes |  | One entry per thing to change: its id, and any field that differs from shared. |
| `items[].item_id` | string | yes |  | The item's id, in that kit. |
| `items[].kit_id` | string | yes |  | The kit's id. |
| `shared` | object | no |  | Fields every item gets, unless the item sets its own. |

## kit_items_discard

Take out what expired, or one lot. It does not count as use, so the use rate stays right.

|  |  |
|---|---|
| Route | [`POST /api/kits/{kit_id}/items/{item_id}/discard`](api.md#post-apikitskit_iditemsitem_iddiscard) |
| Read only | no |
| Destructive | yes |

**Arguments**

| Field | Type | Required | Limits | Description |
|---|---|---|---|---|
| `expires_on` | string or null | no |  | Which lot, by its date; empty for the one without a date. null: everything expired. |
| `item_id` | string | yes |  | The item's id, in that kit. |
| `kit_id` | string | yes |  | The kit's id. |
| `qty` | number or null | no | at most 100000 | How many of that lot. null: all of it. |

## kit_items_discard_bulk

Runs kit_items_discard once per item: items holds each call's arguments, shared the arguments they have in common (an item's own win). In order; one failing does not stop the rest, and the reply says how each went. At most 100 items.

|  |  |
|---|---|
| Route | [`POST /api/bulk/kits/items/discard`](api.md#post-apibulkkitsitemsdiscard) |
| Read only | no |
| Destructive | yes |

**Arguments**

| Field | Type | Required | Limits | Description |
|---|---|---|---|---|
| `items` | array of object | yes |  | One entry per thing to change: its id, and any field that differs from shared. |
| `items[].expires_on` | string or null | no |  | Which lot, by its date; empty for the one without a date. null: everything expired. |
| `items[].item_id` | string | yes |  | The item's id, in that kit. |
| `items[].kit_id` | string | yes |  | The kit's id. |
| `items[].qty` | number or null | no | at most 100000 | How many of that lot. null: all of it. |
| `shared` | object | no |  | Fields every item gets, unless the item sets its own. |
| `shared.expires_on` | string or null | no |  | Which lot, by its date; empty for the one without a date. null: everything expired. |
| `shared.qty` | number or null | no | at most 100000 | How many of that lot. null: all of it. |

## kit_items_edit

Change what an item is, when to reorder it or where to buy it. What is left out stays. Its stock and dates change through use, restock, discard and count.

|  |  |
|---|---|
| Route | [`POST /api/kits/{kit_id}/items/{item_id}`](api.md#post-apikitskit_iditemsitem_id) |
| Read only | no |
| Destructive | no |

**Arguments**

| Field | Type | Required | Limits | Description |
|---|---|---|---|---|
| `asin` | string | no | at most 20 characters | Its Amazon product number. |
| `category` | string | no | at most 60 characters |  |
| `expect_rev` | integer or null | no |  | The rev you last saw. An item edited since is refused with 409. |
| `image` | string | no |  | The store's id for its picture, as in the picture's address: 71K8Q+pPgWL at Amazon, <36 characters>.<32 characters>.jpeg at Walmart, GUEST_<36 characters> at Target, costco_<36 characters> for Costco. Empty: looked up by asin. |
| `item_id` | string | yes |  | The item's id, in that kit. |
| `kit_id` | string | yes |  | The kit's id. |
| `lead_days` | integer | no | 0 to 365 | Days from ordering to having it. |
| `manual_rate` | object or null | no |  | How fast it is used. null: learned from what was used. |
| `manual_rate.days` | integer | yes | 1 to 3650 | How many days that much lasts. |
| `manual_rate.qty` | number | yes | at most 100000 |  |
| `name` | string | no | 1 to 160 characters |  |
| `never_expires` | boolean | no |  | It has no date and needs none, such as scissors. |
| `notes` | string | no | at most 1000 characters |  |
| `pack_size` | number | no | at most 100000 | How many come in one pack; what to buy is rounded up to whole packs. |
| `price` | number or null | no | 0 to 1000000 | What one pack cost. |
| `reorder_at` | number or null | no | 0 to 100000 | Buy more at this many or fewer. null: half of target_qty, rounded down. |
| `shelf_months` | integer or null | no | 1 to 600 | How long one usually keeps, in months. Only a hint beside the date field. |
| `target_qty` | number | no | 0 to 100000 | How many the kit should hold. 0 with no reorder_at: only kept track of, never on the reorder list. |
| `unit` | string | no | at most 30 characters | What one is: box, pair, bottle. |
| `url` | string | no | at most 2000 characters | Where to buy it again. |

## kit_items_edit_bulk

Runs kit_items_edit once per item: items holds each call's arguments, shared the arguments they have in common (an item's own win). In order; one failing does not stop the rest, and the reply says how each went. At most 100 items.

|  |  |
|---|---|
| Route | [`POST /api/bulk/kits/items`](api.md#post-apibulkkitsitems) |
| Read only | no |
| Destructive | no |

**Arguments**

| Field | Type | Required | Limits | Description |
|---|---|---|---|---|
| `items` | array of object | yes |  | One entry per thing to change: its id, and any field that differs from shared. |
| `items[].asin` | string | no | at most 20 characters | Its Amazon product number. |
| `items[].category` | string | no | at most 60 characters |  |
| `items[].expect_rev` | integer or null | no |  | The rev you last saw. An item edited since is refused with 409. |
| `items[].image` | string | no |  | The store's id for its picture, as in the picture's address: 71K8Q+pPgWL at Amazon, <36 characters>.<32 characters>.jpeg at Walmart, GUEST_<36 characters> at Target, costco_<36 characters> for Costco. Empty: looked up by asin. |
| `items[].item_id` | string | yes |  | The item's id, in that kit. |
| `items[].kit_id` | string | yes |  | The kit's id. |
| `items[].lead_days` | integer | no | 0 to 365 | Days from ordering to having it. |
| `items[].manual_rate` | object or null | no |  | How fast it is used. null: learned from what was used. |
| `items[].manual_rate.days` | integer | yes | 1 to 3650 | How many days that much lasts. |
| `items[].manual_rate.qty` | number | yes | at most 100000 |  |
| `items[].name` | string | no | 1 to 160 characters |  |
| `items[].never_expires` | boolean | no |  | It has no date and needs none, such as scissors. |
| `items[].notes` | string | no | at most 1000 characters |  |
| `items[].pack_size` | number | no | at most 100000 | How many come in one pack; what to buy is rounded up to whole packs. |
| `items[].price` | number or null | no | 0 to 1000000 | What one pack cost. |
| `items[].reorder_at` | number or null | no | 0 to 100000 | Buy more at this many or fewer. null: half of target_qty, rounded down. |
| `items[].shelf_months` | integer or null | no | 1 to 600 | How long one usually keeps, in months. Only a hint beside the date field. |
| `items[].target_qty` | number | no | 0 to 100000 | How many the kit should hold. 0 with no reorder_at: only kept track of, never on the reorder list. |
| `items[].unit` | string | no | at most 30 characters | What one is: box, pair, bottle. |
| `items[].url` | string | no | at most 2000 characters | Where to buy it again. |
| `shared` | object | no |  | Fields every item gets, unless the item sets its own. |
| `shared.asin` | string | no | at most 20 characters | Its Amazon product number. |
| `shared.category` | string | no | at most 60 characters |  |
| `shared.expect_rev` | integer or null | no |  | The rev you last saw. An item edited since is refused with 409. |
| `shared.image` | string | no |  | The store's id for its picture, as in the picture's address: 71K8Q+pPgWL at Amazon, <36 characters>.<32 characters>.jpeg at Walmart, GUEST_<36 characters> at Target, costco_<36 characters> for Costco. Empty: looked up by asin. |
| `shared.lead_days` | integer | no | 0 to 365 | Days from ordering to having it. |
| `shared.manual_rate` | object or null | no |  | How fast it is used. null: learned from what was used. |
| `shared.manual_rate.days` | integer | yes | 1 to 3650 | How many days that much lasts. |
| `shared.manual_rate.qty` | number | yes | at most 100000 |  |
| `shared.name` | string | no | 1 to 160 characters |  |
| `shared.never_expires` | boolean | no |  | It has no date and needs none, such as scissors. |
| `shared.notes` | string | no | at most 1000 characters |  |
| `shared.pack_size` | number | no | at most 100000 | How many come in one pack; what to buy is rounded up to whole packs. |
| `shared.price` | number or null | no | 0 to 1000000 | What one pack cost. |
| `shared.reorder_at` | number or null | no | 0 to 100000 | Buy more at this many or fewer. null: half of target_qty, rounded down. |
| `shared.shelf_months` | integer or null | no | 1 to 600 | How long one usually keeps, in months. Only a hint beside the date field. |
| `shared.target_qty` | number | no | 0 to 100000 | How many the kit should hold. 0 with no reorder_at: only kept track of, never on the reorder list. |
| `shared.unit` | string | no | at most 30 characters | What one is: box, pair, bottle. |
| `shared.url` | string | no | at most 2000 characters | Where to buy it again. |

## kit_items_get

One item, with what happened to its stock.

|  |  |
|---|---|
| Route | [`GET /api/kits/{kit_id}/items/{item_id}`](api.md#get-apikitskit_iditemsitem_id) |
| Read only | yes |
| Destructive | no |

**Arguments**

| Field | Type | Required | Limits | Description |
|---|---|---|---|---|
| `item_id` | string | yes |  | The item's id, in that kit. |
| `kit_id` | string | yes |  | The kit's id. |

## kit_items_import

Add up to 200 items at once, as one import that can be undone in one step. Leave expires_on null for a date you do not have: never guess one.

|  |  |
|---|---|
| Route | [`POST /api/kits/{kit_id}/import`](api.md#post-apikitskit_idimport) |
| Read only | no |
| Destructive | no |

**Arguments**

| Field | Type | Required | Limits | Description |
|---|---|---|---|---|
| `batch_id` | string | no |  | For a list over 200: the batch_id the first call answered with, so one undo takes back all of it. |
| `items` | array of object | yes |  |  |
| `items[].asin` | string | no | at most 20 characters | Its Amazon product number. |
| `items[].category` | string | no | at most 60 characters |  |
| `items[].image` | string | no |  | The store's id for its picture, as in the picture's address: 71K8Q+pPgWL at Amazon, <36 characters>.<32 characters>.jpeg at Walmart, GUEST_<36 characters> at Target, costco_<36 characters> for Costco. Empty: looked up by asin. |
| `items[].lead_days` | integer | no | 0 to 365 | Days from ordering to having it. |
| `items[].lots` | array of object | no |  | What is there now. Two boxes with different dates are two lots. |
| `items[].lots[].expires_on` | string or null | no |  | The date printed on it, good through that day. null when it has none, or it is not known yet. |
| `items[].lots[].qty` | number | yes | at most 100000 |  |
| `items[].manual_rate` | object or null | no |  | How fast it is used. null: learned from what was used. |
| `items[].manual_rate.days` | integer | yes | 1 to 3650 | How many days that much lasts. |
| `items[].manual_rate.qty` | number | yes | at most 100000 |  |
| `items[].name` | string | yes | 1 to 160 characters |  |
| `items[].never_expires` | boolean | no |  | It has no date and needs none, such as scissors. |
| `items[].notes` | string | no | at most 1000 characters |  |
| `items[].pack_size` | number | no | at most 100000 | How many come in one pack; what to buy is rounded up to whole packs. |
| `items[].price` | number or null | no | 0 to 1000000 | What one pack cost. |
| `items[].reorder_at` | number or null | no | 0 to 100000 | Buy more at this many or fewer. null: half of target_qty, rounded down. |
| `items[].shelf_months` | integer or null | no | 1 to 600 | How long one usually keeps, in months. Only a hint beside the date field. |
| `items[].target_qty` | number | no | 0 to 100000 | How many the kit should hold. 0 with no reorder_at: only kept track of, never on the reorder list. |
| `items[].unit` | string | no | at most 30 characters | What one is: box, pair, bottle. |
| `items[].url` | string | no | at most 2000 characters | Where to buy it again. |
| `kit_id` | string | yes |  | The kit's id. |

## kit_items_list

The items in every kit you may open, or the ones that need something: what to buy, what expired, what is about to.

|  |  |
|---|---|
| Route | [`GET /api/kit-items`](api.md#get-apikit-items) |
| Read only | yes |
| Destructive | no |

**Arguments**

| Field | Type | Required | Limits | Description |
|---|---|---|---|---|
| `dir` | string | no | one of `asc`, `desc` | Default asc. |
| `kit_id` | string | no |  | Only this kit. |
| `limit` | integer | no | 1 to 1000; default `200` | Rows to return. Default 200. |
| `offset` | integer | no | at least 0 | Rows to skip: the next value of the previous page. |
| `q` | string | no | at most 100 characters | Words in the item's, its category's or its kit's name. |
| `show` | string | no | one of `attention`, `reorder`, `on_order`, `expired`, `expiring`, `date_missing`, `all`; default `all` | attention: anything expired, out, low, expiring within 30 days or missing a date. reorder: what to buy. expiring: within 90 days. Default all. |
| `sort` | string | no | one of ``, `name`, `kit_name`, `usable_qty`, `next_expiry`, `runs_out_on`, `suggested_qty` | Default: what matters most first, or by name within one kit. |

## kit_items_mark_ordered

Note that more is on its way, so it leaves the reorder list. This buys nothing. When it arrives, restock with received true.

|  |  |
|---|---|
| Route | [`POST /api/kits/{kit_id}/items/{item_id}/order`](api.md#post-apikitskit_iditemsitem_idorder) |
| Read only | no |
| Destructive | no |

**Arguments**

| Field | Type | Required | Limits | Description |
|---|---|---|---|---|
| `item_id` | string | yes |  | The item's id, in that kit. |
| `kit_id` | string | yes |  | The kit's id. |
| `ordered_on` | string or null | no |  | null: today. |
| `qty` | number or null | yes | at most 100000 | How many were ordered. null: it is not on order after all. |

## kit_items_mark_ordered_bulk

Runs kit_items_mark_ordered once per item: items holds each call's arguments, shared the arguments they have in common (an item's own win). In order; one failing does not stop the rest, and the reply says how each went. At most 100 items.

|  |  |
|---|---|
| Route | [`POST /api/bulk/kits/items/order`](api.md#post-apibulkkitsitemsorder) |
| Read only | no |
| Destructive | no |

**Arguments**

| Field | Type | Required | Limits | Description |
|---|---|---|---|---|
| `items` | array of object | yes |  | One entry per thing to change: its id, and any field that differs from shared. |
| `items[].item_id` | string | yes |  | The item's id, in that kit. |
| `items[].kit_id` | string | yes |  | The kit's id. |
| `items[].ordered_on` | string or null | no |  | null: today. |
| `items[].qty` | number or null | no | at most 100000 | How many were ordered. null: it is not on order after all. |
| `shared` | object | no |  | Fields every item gets, unless the item sets its own. |
| `shared.ordered_on` | string or null | no |  | null: today. |
| `shared.qty` | number or null | no | at most 100000 | How many were ordered. null: it is not on order after all. |

## kit_items_move

Put an item in another kit, with its stock, dates and history. It keeps its id. This is how an item sorted into the wrong kit is put right; moving it back undoes it.

|  |  |
|---|---|
| Route | [`POST /api/kits/{kit_id}/items/{item_id}/move`](api.md#post-apikitskit_iditemsitem_idmove) |
| Read only | no |
| Destructive | no |

**Arguments**

| Field | Type | Required | Limits | Description |
|---|---|---|---|---|
| `item_id` | string | yes |  | The item's id, in that kit. |
| `kit_id` | string | yes |  | The kit's id. |
| `to_kit_id` | string | yes |  | The kit to put it in. You need edit access to both. |

## kit_items_move_bulk

Runs kit_items_move once per item: items holds each call's arguments, shared the arguments they have in common (an item's own win). In order; one failing does not stop the rest, and the reply says how each went. At most 100 items.

|  |  |
|---|---|
| Route | [`POST /api/bulk/kits/items/move`](api.md#post-apibulkkitsitemsmove) |
| Read only | no |
| Destructive | no |

**Arguments**

| Field | Type | Required | Limits | Description |
|---|---|---|---|---|
| `items` | array of object | yes |  | One entry per thing to change: its id, and any field that differs from shared. |
| `items[].item_id` | string | yes |  | The item's id, in that kit. |
| `items[].kit_id` | string | yes |  | The kit's id. |
| `items[].to_kit_id` | string | no |  | The kit to put it in. You need edit access to both. |
| `shared` | object | no |  | Fields every item gets, unless the item sets its own. |
| `shared.to_kit_id` | string | no |  | The kit to put it in. You need edit access to both. |

## kit_items_restock

Add stock, with its expiration dates. Read the date off the package; never work one out.

|  |  |
|---|---|
| Route | [`POST /api/kits/{kit_id}/items/{item_id}/restock`](api.md#post-apikitskit_iditemsitem_idrestock) |
| Read only | no |
| Destructive | no |

**Arguments**

| Field | Type | Required | Limits | Description |
|---|---|---|---|---|
| `item_id` | string | yes |  | The item's id, in that kit. |
| `kit_id` | string | yes |  | The kit's id. |
| `lots` | array of object | yes |  | What came in, each with the date printed on it. |
| `lots[].expires_on` | string or null | no |  | The date printed on it, good through that day. null when it has none, or it is not known yet. |
| `lots[].qty` | number | yes | at most 100000 |  |
| `received` | boolean | no |  | It is the order that was on its way, which this closes. |

## kit_items_restock_bulk

Runs kit_items_restock once per item: items holds each call's arguments, shared the arguments they have in common (an item's own win). In order; one failing does not stop the rest, and the reply says how each went. At most 100 items.

|  |  |
|---|---|
| Route | [`POST /api/bulk/kits/items/restock`](api.md#post-apibulkkitsitemsrestock) |
| Read only | no |
| Destructive | no |

**Arguments**

| Field | Type | Required | Limits | Description |
|---|---|---|---|---|
| `items` | array of object | yes |  | One entry per thing to change: its id, and any field that differs from shared. |
| `items[].item_id` | string | yes |  | The item's id, in that kit. |
| `items[].kit_id` | string | yes |  | The kit's id. |
| `items[].lots` | array of object | no |  | What came in, each with the date printed on it. |
| `items[].lots[].expires_on` | string or null | no |  | The date printed on it, good through that day. null when it has none, or it is not known yet. |
| `items[].lots[].qty` | number | yes | at most 100000 |  |
| `items[].received` | boolean | no |  | It is the order that was on its way, which this closes. |
| `shared` | object | no |  | Fields every item gets, unless the item sets its own. |
| `shared.lots` | array of object | no |  | What came in, each with the date printed on it. |
| `shared.lots[].expires_on` | string or null | no |  | The date printed on it, good through that day. null when it has none, or it is not known yet. |
| `shared.lots[].qty` | number | yes | at most 100000 |  |
| `shared.received` | boolean | no |  | It is the order that was on its way, which this closes. |

## kit_items_restore

Put back an item removed in the last 10 minutes.

|  |  |
|---|---|
| Route | [`POST /api/kits/{kit_id}/items/{item_id}/restore`](api.md#post-apikitskit_iditemsitem_idrestore) |
| Read only | no |
| Destructive | no |

**Arguments**

| Field | Type | Required | Limits | Description |
|---|---|---|---|---|
| `item_id` | string | yes |  | The item's id, in that kit. |
| `kit_id` | string | yes |  | The kit's id. |

## kit_items_restore_bulk

Runs kit_items_restore once per item: items holds each call's arguments, shared the arguments they have in common (an item's own win). In order; one failing does not stop the rest, and the reply says how each went. At most 100 items.

|  |  |
|---|---|
| Route | [`POST /api/bulk/kits/items/restore`](api.md#post-apibulkkitsitemsrestore) |
| Read only | no |
| Destructive | no |

**Arguments**

| Field | Type | Required | Limits | Description |
|---|---|---|---|---|
| `items` | array of object | yes |  | One entry per thing to change: its id, and any field that differs from shared. |
| `items[].item_id` | string | yes |  | The item's id, in that kit. |
| `items[].kit_id` | string | yes |  | The kit's id. |
| `shared` | object | no |  | Fields every item gets, unless the item sets its own. |

## kit_items_suggest_kits

Which of the kits you can change each item belongs in, or a new kit to make for it, going by the names of the kits and what is in them. It saves nothing: make the new kits (POST /api/kits), then import each kit's items into it. It matches words, so use your own judgment where sure is false.

|  |  |
|---|---|
| Route | [`POST /api/import/sort`](api.md#post-apiimportsort) |
| Read only | yes |
| Destructive | no |

**Arguments**

| Field | Type | Required | Limits | Description |
|---|---|---|---|---|
| `items` | array of object | yes |  |  |
| `items[].asin` | string | no | at most 20 characters | Its Amazon product number, if known. |
| `items[].category` | string | no | at most 60 characters |  |
| `items[].name` | string | yes | 1 to 160 characters |  |

## kit_items_undo

Take back the item's latest use, restock, discard or count. Refused once something else happened to it.

|  |  |
|---|---|
| Route | [`POST /api/kits/{kit_id}/items/{item_id}/undo`](api.md#post-apikitskit_iditemsitem_idundo) |
| Read only | no |
| Destructive | no |

**Arguments**

| Field | Type | Required | Limits | Description |
|---|---|---|---|---|
| `change_id` | string | yes |  | The change_id a stock change answered with. |
| `item_id` | string | yes |  | The item's id, in that kit. |
| `kit_id` | string | yes |  | The kit's id. |

## kit_items_undo_import

Remove every item an import added that is still in the kit.

|  |  |
|---|---|
| Route | [`POST /api/kits/{kit_id}/import/{batch_id}/undo`](api.md#post-apikitskit_idimportbatch_idundo) |
| Read only | no |
| Destructive | yes |

**Arguments**

| Field | Type | Required | Limits | Description |
|---|---|---|---|---|
| `batch_id` | string | yes |  | The batch_id the import answered with. |
| `kit_id` | string | yes |  | The kit's id. |

## kit_items_use

Take some out because it was used. It comes from the lot that expires soonest, and the use rate is learned from this.

|  |  |
|---|---|
| Route | [`POST /api/kits/{kit_id}/items/{item_id}/use`](api.md#post-apikitskit_iditemsitem_iduse) |
| Read only | no |
| Destructive | no |

**Arguments**

| Field | Type | Required | Limits | Description |
|---|---|---|---|---|
| `item_id` | string | yes |  | The item's id, in that kit. |
| `kit_id` | string | yes |  | The kit's id. |
| `qty` | number | no | at most 100000; default `1` |  |

## kit_items_use_bulk

Runs kit_items_use once per item: items holds each call's arguments, shared the arguments they have in common (an item's own win). In order; one failing does not stop the rest, and the reply says how each went. At most 100 items.

|  |  |
|---|---|
| Route | [`POST /api/bulk/kits/items/use`](api.md#post-apibulkkitsitemsuse) |
| Read only | no |
| Destructive | no |

**Arguments**

| Field | Type | Required | Limits | Description |
|---|---|---|---|---|
| `items` | array of object | yes |  | One entry per thing to change: its id, and any field that differs from shared. |
| `items[].item_id` | string | yes |  | The item's id, in that kit. |
| `items[].kit_id` | string | yes |  | The kit's id. |
| `items[].qty` | number | no | at most 100000; default `1` |  |
| `shared` | object | no |  | Fields every item gets, unless the item sets its own. |
| `shared.qty` | number | no | at most 100000; default `1` |  |

## kit_templates_list

Ready-made lists to start a kit from, each with its items, how many of each, and the published advice it draws on; not every item comes from it. A starting point, not medical advice.

|  |  |
|---|---|
| Route | [`GET /api/kit-templates`](api.md#get-apikit-templates) |
| Read only | yes |
| Destructive | no |

**Arguments**

| Field | Type | Required | Limits | Description |
|---|---|---|---|---|

## kits_create

Make a kit, empty or from a starter kit. A starter kit's items come with a target and no stock: restock each with what you have.

|  |  |
|---|---|
| Route | [`POST /api/kits`](api.md#post-apikits) |
| Read only | no |
| Destructive | no |

**Arguments**

| Field | Type | Required | Limits | Description |
|---|---|---|---|---|
| `location` | string | no | at most 120 characters | Where it is kept. |
| `name` | string | yes | 1 to 80 characters |  |
| `notes` | string | no | at most 2000 characters |  |
| `situation` | string | no | at most 60 characters | What it is for: car, hiking, power outage. |
| `template_id` | string | no |  | Start with a starter kit's items (kit-templates). Empty: an empty kit. |

## kits_delete

Delete one of your own kits and everything in it. It can be restored for 10 minutes.

|  |  |
|---|---|
| Route | [`POST /api/kits/{kit_id}/delete`](api.md#post-apikitskit_iddelete) |
| Read only | no |
| Destructive | yes |

**Arguments**

| Field | Type | Required | Limits | Description |
|---|---|---|---|---|
| `kit_id` | string | yes |  | The kit's id. |

## kits_delete_bulk

Runs kits_delete once per item: items holds each call's arguments, shared the arguments they have in common (an item's own win). In order; one failing does not stop the rest, and the reply says how each went. At most 100 items.

|  |  |
|---|---|
| Route | [`POST /api/bulk/kits/delete`](api.md#post-apibulkkitsdelete) |
| Read only | no |
| Destructive | yes |

**Arguments**

| Field | Type | Required | Limits | Description |
|---|---|---|---|---|
| `items` | array of object | yes |  | One entry per thing to change: its id, and any field that differs from shared. |
| `items[].kit_id` | string | yes |  | The kit's id. |
| `shared` | object | no |  | Fields every item gets, unless the item sets its own. |

## kits_duplicate

Make a new kit of your own with the same items, such as one more for a second car. Works for a kit shared with you too.

|  |  |
|---|---|
| Route | [`POST /api/kits/{kit_id}/duplicate`](api.md#post-apikitskit_idduplicate) |
| Read only | no |
| Destructive | no |

**Arguments**

| Field | Type | Required | Limits | Description |
|---|---|---|---|---|
| `kit_id` | string | yes |  | The kit's id. |
| `name` | string | yes | 1 to 80 characters |  |
| `with_stock` | boolean | no |  | Copy the quantities and dates too. Default: only the list. |

## kits_edit

Change a kit's name, situation, location or notes. What is left out stays.

|  |  |
|---|---|
| Route | [`POST /api/kits/{kit_id}`](api.md#post-apikitskit_id) |
| Read only | no |
| Destructive | no |

**Arguments**

| Field | Type | Required | Limits | Description |
|---|---|---|---|---|
| `expect_rev` | integer or null | no |  | The rev you last saw. A kit edited since is refused with 409. |
| `kit_id` | string | yes |  | The kit's id. |
| `location` | string | no | at most 120 characters | Where it is kept. |
| `name` | string | no | 1 to 80 characters |  |
| `notes` | string | no | at most 2000 characters |  |
| `situation` | string | no | at most 60 characters | What it is for: car, hiking, power outage. |

## kits_export

A kit's items and stock without ids or history. The Import screen reads it back, and each item is what the import route takes.

|  |  |
|---|---|
| Route | [`GET /api/kits/{kit_id}/export`](api.md#get-apikitskit_idexport) |
| Read only | yes |
| Destructive | no |

**Arguments**

| Field | Type | Required | Limits | Description |
|---|---|---|---|---|
| `kit_id` | string | yes |  | The kit's id. |

## kits_get

A kit and everything in it: each item's lots and dates, how fast it goes, when it runs out, and whether to buy more.

|  |  |
|---|---|
| Route | [`GET /api/kits/{kit_id}`](api.md#get-apikitskit_id) |
| Read only | yes |
| Destructive | no |

**Arguments**

| Field | Type | Required | Limits | Description |
|---|---|---|---|---|
| `kit_id` | string | yes |  | The kit's id. |

## kits_list

Your kits and the ones shared with you, each with how many of its items have expired, are expiring, or need buying.

|  |  |
|---|---|
| Route | [`GET /api/kits`](api.md#get-apikits) |
| Read only | yes |
| Destructive | no |

**Arguments**

| Field | Type | Required | Limits | Description |
|---|---|---|---|---|
| `dir` | string | no | one of `asc`, `desc` | Default asc. |
| `limit` | integer | no | 1 to 1000; default `200` | Rows to return. Default 200. |
| `offset` | integer | no | at least 0 | Rows to skip: the next value of the previous page. |
| `q` | string | no | at most 100 characters | Words in the name, situation or location. |
| `sort` | any | no |  | Default name. |

## kits_mark_checked

Note the day somebody last went through the kit.

|  |  |
|---|---|
| Route | [`POST /api/kits/{kit_id}/checked`](api.md#post-apikitskit_idchecked) |
| Read only | no |
| Destructive | no |

**Arguments**

| Field | Type | Required | Limits | Description |
|---|---|---|---|---|
| `day` | string or null | yes |  | The day it was checked; null for never. |
| `kit_id` | string | yes |  | The kit's id. |

## kits_overview

All your kits and those shared with you at once: how many items have expired, are expiring, need buying or miss a date.

|  |  |
|---|---|
| Route | [`GET /api/overview`](api.md#get-apioverview) |
| Read only | yes |
| Destructive | no |

**Arguments**

| Field | Type | Required | Limits | Description |
|---|---|---|---|---|

## kits_reorder_list

What to buy, or what is on its way, with each thing listed once however many of your kits need it: how many in all, and how many for each kit. Items are the same thing when they are the same product, or have the same name and do not say they are different products.

|  |  |
|---|---|
| Route | [`GET /api/reorder`](api.md#get-apireorder) |
| Read only | yes |
| Destructive | no |

**Arguments**

| Field | Type | Required | Limits | Description |
|---|---|---|---|---|
| `dir` | string | no | one of `asc`, `desc` | Default asc. |
| `limit` | integer | no | 1 to 1000; default `200` | Rows to return. Default 200. |
| `offset` | integer | no | at least 0 | Rows to skip: the next value of the previous page. |
| `show` | string | no | one of `reorder`, `on_order`; default `reorder` | reorder: what to buy. on_order: what is on its way. Default reorder. |
| `sort` | string | no | one of ``, `name`, `usable_qty`, `suggested_qty` | Default: what matters most first. |

## kits_restore

Put back a kit you deleted in the last 10 minutes, with its items and the people it was shared with.

|  |  |
|---|---|
| Route | [`POST /api/kits/{kit_id}/restore`](api.md#post-apikitskit_idrestore) |
| Read only | no |
| Destructive | no |

**Arguments**

| Field | Type | Required | Limits | Description |
|---|---|---|---|---|
| `kit_id` | string | yes |  | The kit's id. |

## kits_restore_bulk

Runs kits_restore once per item: items holds each call's arguments, shared the arguments they have in common (an item's own win). In order; one failing does not stop the rest, and the reply says how each went. At most 100 items.

|  |  |
|---|---|
| Route | [`POST /api/bulk/kits/restore`](api.md#post-apibulkkitsrestore) |
| Read only | no |
| Destructive | no |

**Arguments**

| Field | Type | Required | Limits | Description |
|---|---|---|---|---|
| `items` | array of object | yes |  | One entry per thing to change: its id, and any field that differs from shared. |
| `items[].kit_id` | string | yes |  | The kit's id. |
| `shared` | object | no |  | Fields every item gets, unless the item sets its own. |

## kits_share

Let someone open one of your own kits, or change what they may do with it.

|  |  |
|---|---|
| Route | [`POST /api/kits/{kit_id}/share`](api.md#post-apikitskit_idshare) |
| Read only | no |
| Destructive | no |

**Arguments**

| Field | Type | Required | Limits | Description |
|---|---|---|---|---|
| `access` | string | yes | one of `view`, `edit` | view looks; edit also changes items and stock. Neither can share or delete the kit. |
| `kit_id` | string | yes |  | The kit's id. |
| `user_id` | integer | yes |  | Who, by id (GET /api/team). |

## kits_unshare

Take someone's access to your kit away, or give up your own access to one shared with you.

|  |  |
|---|---|
| Route | [`POST /api/kits/{kit_id}/share/{user_id}/remove`](api.md#post-apikitskit_idshareuser_idremove) |
| Read only | no |
| Destructive | no |

**Arguments**

| Field | Type | Required | Limits | Description |
|---|---|---|---|---|
| `kit_id` | string | yes |  | The kit's id. |
| `user_id` | integer | yes |  | Who loses access. |

## label_my_session

Give one of your devices a name (at most 80 characters; empty clears it). expect, when given, is the name you think it has now.

|  |  |
|---|---|
| Route | [`POST /api/account/sessions/{session_id}/label`](api.md#post-apiaccountsessionssession_idlabel) |
| Read only | no |
| Destructive | no |

**Arguments**

| Field | Type | Required | Limits | Description |
|---|---|---|---|---|
| `expect` | string or null | no |  | The name you think it has. Answers 409 if it has another. |
| `label` | string | yes | at most 80 characters | At most 80 characters. |
| `session_id` | string | yes |  | The device's id, from GET /api/account/sessions or GET /api/admin/users/{user_id}/sessions (list_my_sessions or admin_list_user_sessions over MCP). |

## list_my_sessions

Where your account is signed in, a page at a time: id, when it started and was last seen, the browser, and the name you gave it. Through an API key no device is current. next is the offset of the following page, or null on the last one.

|  |  |
|---|---|
| Route | [`GET /api/account/sessions`](api.md#get-apiaccountsessions) |
| Read only | yes |
| Destructive | no |

**Arguments**

| Field | Type | Required | Limits | Description |
|---|---|---|---|---|
| `limit` | integer | no | 1 to 1000; default `200` | Rows to return. Default 200. |
| `offset` | integer | no | at least 0 | Rows to skip: the next value of the previous page. |

## list_team

People with an active account, a page at a time: id and display name. Use the id wherever another tool asks for a user. next is the offset of the following page, or null on the last one.

|  |  |
|---|---|
| Route | [`GET /api/team`](api.md#get-apiteam) |
| Read only | yes |
| Destructive | no |

**Arguments**

| Field | Type | Required | Limits | Description |
|---|---|---|---|---|
| `limit` | integer | no | 1 to 1000; default `200` | Rows to return. Default 200. |
| `offset` | integer | no | at least 0 | Rows to skip: the next value of the previous page. |

## mint_api_key

Makes an agent key: acts as the same account as the calling key, an hour by default (expires_in_minutes, 1-1440, never past the calling key's expiry), with the calling key's role or a lower one. Use it to call this HTTP API directly, with Authorization: Bearer <credential>, for bulk work, large data or a route that has no MCP tool. It is revoked with the calling key, cannot make agent keys itself, and a key holds at most 5 live ones. Answers the key and its credential (shown only now), the server's base_url, the API reference's address and the address that revokes it.

|  |  |
|---|---|
| Route | [`POST /api/keys/self/mint`](api.md#post-apikeysselfmint) |
| Read only | no |
| Destructive | no |

**Arguments**

| Field | Type | Required | Limits | Description |
|---|---|---|---|---|
| `expires_in_minutes` | integer or null | no | 1 to 1440 | 1-1440 (24 hours). Default 60. Never later than the calling key's own expiry. |
| `name` | string | no | at most 80 characters | A label for the key list. Default: Agent key. |
| `role` | string | no | one of `admin`, `user`, `viewer` | Default: the calling key's role. May be lower, never higher. |

## my_storage

How many bytes your files use, and your quota (files.quota_bytes_per_user, always above 0).

|  |  |
|---|---|
| Route | [`GET /api/account/storage`](api.md#get-apiaccountstorage) |
| Read only | yes |
| Destructive | no |

**Arguments**

| Field | Type | Required | Limits | Description |
|---|---|---|---|---|

## rename_account

Change your own display name (1-80 characters). expect, when given, is the name you think it has now; if someone changed it meanwhile the rename is refused with the current name, so nothing is overwritten unseen.

|  |  |
|---|---|
| Route | [`POST /api/account/rename`](api.md#post-apiaccountrename) |
| Read only | no |
| Destructive | no |

**Arguments**

| Field | Type | Required | Limits | Description |
|---|---|---|---|---|
| `display_name` | string | yes | 1 to 80 characters |  |
| `expect` | string or null | no |  |  |

## revoke_my_other_sessions

End every session your account has: through an API key there is no current device to keep, so every browser signs in again. API keys keep working. Answers with how many were removed.

|  |  |
|---|---|
| Route | [`POST /api/account/sessions/revoke-others`](api.md#post-apiaccountsessionsrevoke-others) |
| Read only | no |
| Destructive | yes |

**Arguments**

| Field | Type | Required | Limits | Description |
|---|---|---|---|---|

## revoke_my_session

End one of your signed-in sessions; that browser has to sign in again.

|  |  |
|---|---|
| Route | [`POST /api/account/sessions/{session_id}/revoke`](api.md#post-apiaccountsessionssession_idrevoke) |
| Read only | no |
| Destructive | yes |

**Arguments**

| Field | Type | Required | Limits | Description |
|---|---|---|---|---|
| `session_id` | string | yes |  | The device's id, from GET /api/account/sessions or GET /api/admin/users/{user_id}/sessions (list_my_sessions or admin_list_user_sessions over MCP). |

## revoke_my_session_bulk

Runs revoke_my_session once per item: items holds each call's arguments, shared the arguments they have in common (an item's own win). In order; one failing does not stop the rest, and the reply says how each went. At most 100 items.

|  |  |
|---|---|
| Route | [`POST /api/bulk/account/sessions/revoke`](api.md#post-apibulkaccountsessionsrevoke) |
| Read only | no |
| Destructive | yes |

**Arguments**

| Field | Type | Required | Limits | Description |
|---|---|---|---|---|
| `items` | array of object | yes |  | One entry per thing to change: its id, and any field that differs from shared. |
| `items[].session_id` | string | yes |  | The device's id, from GET /api/account/sessions or GET /api/admin/users/{user_id}/sessions (list_my_sessions or admin_list_user_sessions over MCP). |
| `shared` | object | no |  | Fields every item gets, unless the item sets its own. |

## set_shortcuts

Replace your changed keyboard shortcuts: action name to binding, such as "search": "Mod+K" (Mod is Cmd on a Mac, Ctrl elsewhere). Send the whole set; an empty binding switches a key off, and {} puts every key back to its default. whoami shows the current set.

|  |  |
|---|---|
| Route | [`POST /api/account/shortcuts`](api.md#post-apiaccountshortcuts) |
| Read only | no |
| Destructive | no |

**Arguments**

| Field | Type | Required | Limits | Description |
|---|---|---|---|---|
| `shortcuts` | map of string | yes |  | Action name to binding, such as "search": "Mod+K". Mod is Cmd on a Mac and Ctrl elsewhere. Only changed shortcuts are listed; an empty binding switches that key off. Replaces the whole set; {} puts every key back to its default. |

## set_theme

Switch to another theme from your list (or the defaults), by its id.

|  |  |
|---|---|
| Route | [`POST /api/account/theme`](api.md#post-apiaccounttheme) |
| Read only | no |
| Destructive | no |

**Arguments**

| Field | Type | Required | Limits | Description |
|---|---|---|---|---|
| `theme_id` | string | yes |  | A theme's id. Empty for the first in the list. |

## set_themes

Replace your whole list of color themes (1 to 40) and pick the one you use. themes: null goes back to following the app's defaults. A theme is the Theme schema in the API reference (config/api.json): id, name, mode light|dark, accent, second, and optional colors as #rrggbb. whoami shows the current list.

|  |  |
|---|---|
| Route | [`POST /api/account/themes`](api.md#post-apiaccountthemes) |
| Read only | no |
| Destructive | no |

**Arguments**

| Field | Type | Required | Limits | Description |
|---|---|---|---|---|
| `builtins` | integer | no |  | Which built-in themes this list has seen: the highest since in Theme.builtIn (static/js/theme.js) when it was saved. Built-in themes added after that join the list the browser shows. Left out: 0, the first ones. |
| `theme_id` | string | no |  | The theme you use. |
| `themes` | array of object or null | no |  | Your whole list, 1 to 40 themes. null goes back to following the app's defaults. |
| `themes[].accent` | string | yes |  | The main color: what you can press. |
| `themes[].background` | string | no |  | The page. Left out: the mode's own. |
| `themes[].button` | object or null | no |  | How the theme's buttons look. A choice left out is the default (rounded, normal, raised, normal). |
| `themes[].button.case` | string | no | one of `normal`, `upper` |  |
| `themes[].button.depth` | string | no | one of `flat`, `raised`, `glossy` |  |
| `themes[].button.shape` | string | no | one of `square`, `soft`, `rounded`, `pill` |  |
| `themes[].button.weight` | string | no | one of `normal`, `medium`, `bold` |  |
| `themes[].dark` | object or null | no |  | A light theme's colors for dark mode, kept while it is light. Switching the theme to dark swaps them in. A light theme's light (or a dark theme's dark) is dropped. |
| `themes[].dark.accent` | string | yes |  | The main color: what you can press. |
| `themes[].dark.background` | string | no |  | The page. Left out: the mode's own. |
| `themes[].dark.overrides` | map of string | no |  | Worked-out colors replaced by name: text, accent, accentFg, accentText, second, secondFg, secondText, link, navLink, background, surface, nested, chrome, bar (the bar across the top), barText, info, infoBorder, border, rowOdd and rowEven (alternating table rows), and for each button variant V (Secondary, Success, Danger, Warning, Info, Light, Dark) btnV, btnVFg and btnVText. Leaving one out puts the readable color back. |
| `themes[].dark.second` | string | yes |  | Says where you are: active nav item, headings, info. |
| `themes[].dark.surface` | string | no |  | Cards. Left out: the mode's own. |
| `themes[].id` | string | yes |  | Lower-case letters, digits, - and _, up to 32. |
| `themes[].light` | object or null | no |  | A dark theme's colors for light mode, kept while it is dark. Switching the theme to light swaps them in. |
| `themes[].light.accent` | string | yes |  | The main color: what you can press. |
| `themes[].light.background` | string | no |  | The page. Left out: the mode's own. |
| `themes[].light.overrides` | map of string | no |  | Worked-out colors replaced by name: text, accent, accentFg, accentText, second, secondFg, secondText, link, navLink, background, surface, nested, chrome, bar (the bar across the top), barText, info, infoBorder, border, rowOdd and rowEven (alternating table rows), and for each button variant V (Secondary, Success, Danger, Warning, Info, Light, Dark) btnV, btnVFg and btnVText. Leaving one out puts the readable color back. |
| `themes[].light.second` | string | yes |  | Says where you are: active nav item, headings, info. |
| `themes[].light.surface` | string | no |  | Cards. Left out: the mode's own. |
| `themes[].mode` | string | yes | one of `light`, `dark` |  |
| `themes[].name` | string | yes |  | 1 to 60 characters. |
| `themes[].overrides` | map of string | no |  | Worked-out colors replaced by name: text, accent, accentFg, accentText, second, secondFg, secondText, link, navLink, background, surface, nested, chrome, bar (the bar across the top), barText, info, infoBorder, border, rowOdd and rowEven (alternating table rows), and for each button variant V (Secondary, Success, Danger, Warning, Info, Light, Dark) btnV, btnVFg and btnVText. Leaving one out puts the readable color back. |
| `themes[].second` | string | yes |  | Says where you are: active nav item, headings, info. |
| `themes[].surface` | string | no |  | Cards. Left out: the mode's own. |

## whoami

The account this API key belongs to, the role it acts with (role -- never higher than the key's own scope), and the account's own role.

|  |  |
|---|---|
| Route | [`GET /api/me`](api.md#get-apime) |
| Read only | yes |
| Destructive | no |

**Arguments**

| Field | Type | Required | Limits | Description |
|---|---|---|---|---|

## HTTP only

Routes an API key may call that have no tool, and why.

| Route | Why |
|---|---|
| [`GET /api/admin/users/{user_id}/keys`](api.md#get-apiadminusersuser_idkeys) | Manages API keys, which no MCP tool does. |
| [`GET /api/api.json`](api.md#get-apiapijson) | The API reference itself; GET /api/mcp.json is the MCP one. |
| [`GET /api/api.md`](api.md#get-apiapimd) | The API reference itself, for people; GET /api/api.json is the same as JSON. |
| [`GET /api/item-picture`](api.md#get-apiitem-picture) | it answers with the bytes of a picture, for the rows on the screen |
| [`GET /api/mcp.json`](api.md#get-apimcpjson) | The MCP reference itself; tools/list gives the same list. |
| [`GET /api/mcp.md`](api.md#get-apimcpmd) | The MCP reference itself, for people; tools/list gives the same list. |
| [`GET /api/owner/instances`](api.md#get-apiownerinstances) | For ProjectPortal's control key, which calls the HTTP API; an MCP connection works inside one instance. |
| [`GET /metrics`](api.md#get-metrics) | Scraped by Prometheus over HTTP. |
| [`POST /api/admin/keys/{key_id}/revoke`](api.md#post-apiadminkeyskey_idrevoke) | Manages API keys, which no MCP tool does. |
| [`POST /api/admin/users/{user_id}/export`](api.md#post-apiadminusersuser_idexport) | a transfer bundle is a binary stream |
| [`POST /api/admin/users/{user_id}/import`](api.md#post-apiadminusersuser_idimport) | a transfer bundle is a binary stream |
| [`POST /api/admin/users/{user_id}/keys`](api.md#post-apiadminusersuser_idkeys) | Makes an API key, which no MCP tool does. |
| [`POST /api/files/{file_id}/chunks/{index}`](api.md#post-apifilesfile_idchunksindex) | File bytes: MCP messages are JSON, and clients cap their size. files_start_upload says where to send each piece, with the same key. |
| [`POST /api/import/page`](api.md#post-apiimportpage) | it hands back a raw web page for the Import screen to read; kit_items_import takes the items themselves |
| [`POST /api/keys/self/revoke`](api.md#post-apikeysselfrevoke) | Revokes the calling key: over MCP it would end the connection's own key. |
| [`POST /api/keys/self/rotate`](api.md#post-apikeysselfrotate) | Makes an API key's credential, which no MCP tool does. |
| [`POST /api/logout`](api.md#post-apilogout) | Ends a browser session; a key has none to end. |
| [`POST /api/logs/events`](api.md#post-apilogsevents) | The browser's own activity reports (track.js), not an action. |
| [`POST /api/owner/instances`](api.md#post-apiownerinstances) | For ProjectPortal's control key, which calls the HTTP API; an MCP connection works inside one instance. |
| [`POST /api/owner/instances/{iid}/admins`](api.md#post-apiownerinstancesiidadmins) | For ProjectPortal's control key, which calls the HTTP API; an MCP connection works inside one instance. |
| [`POST /api/owner/instances/{iid}/rename`](api.md#post-apiownerinstancesiidrename) | For ProjectPortal's control key, which calls the HTTP API; an MCP connection works inside one instance. |
| [`POST /api/owner/instances/{iid}/users/{user_id}/move`](api.md#post-apiownerinstancesiidusersuser_idmove) | For ProjectPortal's control key, which calls the HTTP API; an MCP connection works inside one instance. |
| [`POST /api/portal/owner-login-link`](api.md#post-apiportalowner-login-link) | ProjectPortal's own call: a way in as the owner is never an agent's tool. |
| [`POST /mcp`](api.md#post-mcp) | The MCP endpoint itself. |
