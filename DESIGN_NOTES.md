# Tandora Changelog design notes

The staff design draws from the application recording on the [Propoze homepage](https://propoze.app/). The reference uses a narrow document column, divider-led lists, compact pill actions, and a toolbar above the editor. Tandora applies that hierarchy to updates, settings, and account workflows.

## Staff workspace

- Use a quiet white navigation rail and a slim workspace bar. The active route gets a tinted background.
- Keep update rows in a single, readable column. Separate releases with dividers and keep covers secondary to titles, status, and actions.
- Put the editor title and its actions in a compact toolbar. Use a white form surface with room for longer content and native controls.
- Center login, signup, and password recovery in a single panel with a visible task heading and a full-width primary action.
- Preserve Tandora blue `#315bd6` and hover blue `#2449bb`, the existing light canvas, and the staff typeface. Keep customer category colors and pair status colors with text.
- Let action groups wrap on narrow screens and retain visible keyboard focus.

## Public release pages

Staff and built-in public pages share the locally served Zoho Puvi typeface. Public release pages retain their framed banner, pinned-release panel, and release cards. They use the existing public blue `#284bb0` and wash `#f2f5fc`.

## Staff layout refinements

- Keep the staff index on white with a narrow reading column and horizontal dividers. Each row shows category, title, status, date, and two direct actions. Put deletion behind the row’s disclosure.
- Use the top bar for search and creation. Search matches titles and categories. Status and date order apply to the full result set and persist through pagination.
- Give the editor and preview their own action bar. Existing release artwork spans the canvas above the document, and new releases use a Tandora blue cover until artwork is saved. Settings forms use the same document spacing.

Links, Categories, Team, Integrations, and Billing use the same white list surface and reading width as Updates. Integration details and management forms use the document toolbar and centered content surface. Sign-in, signup, and recovery use the same button and field styles in a narrower account panel.

## Staff route coverage

- Publishing includes the update index, create and edit, preview, pinned update, Links, and Categories.
- Settings includes public-page settings, widget settings, release preferences, integrations, individual integration setup, and supported embed instructions.
- Administration includes the Team list and member forms, personal profile, company settings, and Billing. Account access includes sign-in, signup, affiliate signup, and password recovery.
- Navigation keeps the parent section selected on detail screens and provides a section-specific return link. Mutation and OAuth redirect endpoints keep their existing behavior.

## Shared staff and public patterns

Staff and built-in public pages draw their ink, muted text, blue, borders, focus color, and control sizing from the same local tokens. Both use the same category label with a color marker and matching date formatting. The public header provides consistent links between the changelog and company links. Release detail is a single reading column with a return link, title, metadata, and optional cover. The embedded widget uses a compact version of the same release typography and respects the company’s widget customization.
