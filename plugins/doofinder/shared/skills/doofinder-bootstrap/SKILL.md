---
name: doofinder-bootstrap
description: Use for Doofinder requests to list stores or search engines, preview search results, read analytics, manage store settings or search rules, or find a page in the Doofinder admin.
---

## Choose the store

1. Before the first Doofinder request in a session, call `account_info` with no arguments. Keep each store's name, site URL and `store_id` together with its own `search_engines`. Use this information for the current session only.
2. For a list of available stores or engines, show the names and relevant details without requiring a selection. If no stores are available, say so and stop.
3. For store-specific work, match the user's choice by name or domain. Reuse their selection for follow-ups unless they switch stores. If there's only one store and the request fits it, use it. If the choice is missing or unclear, ask “Which store should I use?” List the matching names, adding domains to distinguish them, and wait before reading or changing anything. Never substitute another store for one you can't find.
4. For tools requiring an engine, match it within that store by name, language, locale or currency. If several fit, ask which one to use. When switching stores, discard the previous engine selection.
5. Pass the selected store's `store_id` or its engine's `hashid` as required by the tool. Follow the tool's prerequisites. Never guess identifiers or ask the user to supply them.

## Report results

- Always name the store for each read or action, including empty results and failures. If the store has no name, use its domain. Group comparisons by store and identify the engine by name or locale when relevant.
- Say what you found or what changed. Identify rules by their terms or other recognizable details. Report only confirmed outcomes: a requested reindex is not a completed reindex.
- Never display UUIDs, store IDs, engine hashids or other internal identifiers, including in questions, errors or link labels. Summarize tool output instead of pasting it.

## Link to the admin

For reads, changes and navigation requests, call `list_admin_destinations` with the same engine's `hashid` for engine pages or the selected `store_id` for store pages. Omit both only for account pages.

Choose the matching destination by description. Use its exact `url` as the target of a descriptive Markdown link in the user's language. Never print the raw URL, invent a path or append an item ID.

After a successful creation, always include the link when available. If only a management page is returned, link to that page and tell the user what to look for. If no matching URL is available, say so without repeating the action.

For example, after creating **sneakers ↔ trainers**, find the Synonyms page returned by `list_admin_destinations` for that engine. Link the word **Synonyms** to its exact `url` and tell the user to look for **sneakers** on that page. If the tool returns no matching URL, leave **Synonyms** as plain text.
