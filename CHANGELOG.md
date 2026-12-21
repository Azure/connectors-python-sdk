# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

## [1.2.0] - 2026-12-21

### Added

- Add 1,346 async-only generated connector clients, with lazy root exports and
  package type declarations, without regenerating the 103 shipped GA clients.
  The package now exports 1,449 connector clients.
  Generated from the scoped .NET catalog (#322) using the pinned BPM generator
  revision `656f67eb80da002f2de7d9e67a395dd9ef62d23e` and the verified local
  snapshot allowlist (1,439 candidates). Exclude 93 candidates with reproducible
  syntax, lint, type, async-contract, or publication-screen findings; no raw Swagger responses are published.
  These additional clients have not been live-service validated.
  ([#119](https://github.com/Azure/connectors-python-sdk/pull/119))

## [1.1.0] - 2026-12-14

### Changed

- The SDK no longer installs `azure-identity` by default. If your app uses
  `DefaultAzureCredential` or another Azure Identity credential, add
  `azure-identity` to its dependencies. The `dev` extra and the sample
  requirements still include it. ([#120](https://github.com/Azure/connectors-python-sdk/pull/120))

## [1.0.0] - 2026-11-16

First generally available release of `azure-connectors`, with 103 async connector
clients for Python 3.10 and later. This release includes breaking changes from
the previews. Follow the [API migration guide](docs/migration-sync-aio.md) and
[generated naming migration](docs/naming-migration.md) before upgrading.

### Added

- **Per-page parsed and raw responses** — `ConnectorPage` keeps each pager
  page's parsed envelope in `page_model`, its immutable HTTP response in
  `raw_response`, and the continuation token, while still yielding individual
  items through `async for`. Import it from `azure.connectors` or
  `azure.connectors.sdk` when consuming `by_page()`.
- **DataFlows SMS alternate GET send** — `send_sms_get` exposes the connector's
  `GET /sms/send` operation alongside `send_sms` (`POST /sms/send`). The GET
  send is never retried, including when unsafe retries are explicitly enabled;
  ordinary `list_sms` GET reads retain standard retry behavior.

- **DataFlows SMS and ServiceNow generated clients** — adds live-Swagger-generated async operations, typed models, trigger metadata where available, lazy package exports, and mocked-transport tests. ServiceNow knowledge search uses the lazy `list_knowledge_articles` pager and yields article items, not the response envelope.

- **Multipart form-data operations** - adds file uploads for Cloudmersive Convert,
  DocuWare, and Zoho Sign, plus DocuWare's bodyless file delete. `MultipartFile`
  preserves filenames and media types; plain bytes use default file metadata.
  Existing operation signatures remain unchanged. Uploaded filenames retain
  spaces, Unicode, percent signs, and embedded quotes without receiver URL decoding.
- **Explicit scalar-union property maps** — generated models preserve declared string, number (including integer), and Boolean map values without inferring scalar support from empty schemas. A pinned synthetic generated client tests nullable and non-nullable values; no shipped connector client changed because the fresh live definitions contain no explicit scalar-only map union. ([#104](https://github.com/Azure/connectors-python-sdk/issues/104))
- **Azure DevOps (VSTS) and Power Query Dataflows clients** — adds async operations, trigger metadata, lazy package exports, unit tests, and samples.
- **Mapping-compatible model inputs** — generated request bodies and nested model fields now accept either generated dataclasses or arbitrary `Mapping` implementations.
- **Azure Core long-running operations** — generated Kusto and Plumsail operations with an HTTP 202 `Location` polling contract now use awaited `begin_*` methods returning `AsyncLROPoller`. Polling honors `Retry-After` and forwards operation request controls.
- **Generated API documentation site** — adds a MkDocs Material reference for the core SDK and every shipped connector module, strict source-to-site coverage validation, and a GitHub Pages deployment workflow for `main`.
- **Zoho ZeptoMail generated client** — adds five public mail-agent, send-mail, template-mail, and analytics actions. `SendTemplateMailInput.merge_key_detail` remains `List[Dict[str, Any]]` so fixed string fields and arbitrary non-string merge values stay representable. The malformed Swagger type `ReplyToAddresss` is exposed as `ReplyToAddress` without changing the `reply_to` wire field.

### Breaking Changes

- **Generated Python naming migration** — all 103 clients, the lazy registry and
  typing stub now expose canonical module, type, model, method and member names.
  Legacy misspelled imports are not retained. Brands written as one word stay
  one token (`github`, `sharepoint_online`, `clicksend_sms`), and Teams AI
  insight types use `AIInsight` throughout. Naming-only changes preserve
  connection identities, operation IDs, routes, JSON wire fields and enum wire
  values; see the [migration guide](docs/naming-migration.md).
- **Reviewed Swagger operation selection** — the current Plumsail client uses
  nondeprecated revision-2 process execution operations and the revision-2
  process trigger metadata in place of deprecated revision-1 counterparts.
  The Azure DevOps (VSTS) client retains the production work-item-details GET
  but does not expose the Preview variant. These are separate contract changes,
  not renamed Python identifiers; see the [migration guide](docs/naming-migration.md).

- PdfCo response models use `PdfUnsearchableResponse`, `PdfFromXlsXlsxResponse`,
  and `XlsToCsvResponse`/`XlsToHtmlResponse`/`XlsToJsonResponse`/
  `XlsToTxtResponse`/`XlsToXmlResponse` instead of the corresponding
  `PDFUnSearchableResponse`, `PDFFromXLSXLSXResponse`, and `XLSto*Response`
  names. Matching request types now use `PdfUnsearchableInput`,
  `PdfFromXlsXlsxInput`, and `XlsToCsvInput`/`XlsToHtmlInput`/
  `XlsToJsonInput`/`XlsToTxtInput`/`XlsToXmlInput` in place of
  `PdfUnSearchableInput`, `PdfFromXlsxlsxInput`, and the corresponding
  `XLSto*Input` spellings. Operations, serialized fields, and response values
  are unchanged.
- Plivo model imports now use `Sms` and `SendSmsResponse` instead of `SMS` and
  `SendSMSResponse`. The async `send_sms` operation, its route, and JSON wire
  fields remain unchanged.
- **Swagger-required model fields are now required constructor arguments** — generated dataclasses no longer default required properties to `None`.
- **Read collection operations now return Azure Core pagers** — bounded read collections without continuation metadata use `AsyncItemPaged`; mutation and action arrays remain eager operation payloads.
- **Client timeout configuration now uses `timeout`** — generated async
  client constructors use the same keyword as per-operation request controls.
- **Location-backed operations now return pollers** — 44 Kusto and Plumsail operations move from immediate operation names to `begin_*`. Await the call and `poller.result()` while the connector client remains open.
- **Generated operations now use unsuffixed names** — async-only clients remain in `azure.connectors.<connector>`. Remove `_async` from operation calls while retaining `await`; no synchronous mirror is provided.
- **Pageable operations now return Azure Core pagers** — root clients return `AsyncItemPaged`. Pager construction is not awaited; use `async for` or `by_page(continuation_token=...)` for page boundaries.
- **Generated models have one owner** — import dataclasses, aliases, enums, and `TRIGGER_OPERATIONS` from the root `azure.connectors.<connector>` module alongside its async client.
- **Generated clients now use Azure Core pipelines** — clients require a caller-owned `AsyncTokenCredential` or `AzureKeyCredential`. The legacy token-provider classes and `ConnectorClientOptions` have been removed; retry, timeout, `AsyncHttpTransport`, and policy settings are passed directly to the client. Operations also expose keyword-only `timeout`, `headers`, `client_request_id`, and `response_hook` controls.
- **Automatic retries are now method-safe by default** — `GET`, `HEAD`, `OPTIONS`, and `TRACE` retain configured retries. `POST`, `PUT`, `PATCH`, `DELETE`, and unknown methods make one attempt for transient responses and transport errors. Set `retry_unsafe_http_methods=True` directly on a generated client only when replay is acceptable; retry count, timeout, and backoff settings are also direct client keyword arguments. ([#85](https://github.com/Azure/connectors-python-sdk/issues/85))
- Jira `list_issues` now exposes the live optional `fields` query parameter
  instead of sending an internal `fields=*all` default. Pass `fields` and
  `next_page_token` by keyword; `fields` precedes the token in the generated signature.
- This regeneration propagates the Azure Core paging contract to 32 additional
  connectors, extending [Fix Dataverse list pagination (#84)](https://github.com/Azure/connectors-python-sdk/pull/84).
  Pageable operations return items rather than response dictionaries. Iterate
  pagers with `async for`; samples use this contract.

- Seismic Planner `CustomPropertyValues.localizations` now exposes `Dict[str, CustomPropertyDataDisplay]` instead of `Dict[str, Any]`. Callers can access typed values directly, such as `localizations["en-US"].name`. ([Azure/Connectors-NET-SDK#262](https://github.com/Azure/Connectors-NET-SDK/issues/262), AzureUX-BPM PR 17131877)

- Microsoft Dataverse collection operations now return `AsyncItemPaged[dict[str, Any]]` from root clients. Iterate instead of awaiting a single response dictionary; paging preserves and follows `@odata.nextLink` until all rows are returned. ([Azure/Connectors-NET-SDK#208](https://github.com/Azure/Connectors-NET-SDK/issues/208), AzureUX-BPM PR 17086991)

- Regenerated all 99 supported connector clients from current live managed connector metadata using the Azure Core contract generator.
- Corrected generated parameter types across connector operations, including pagination values, numeric identifiers, and Boolean options. Callers must now pass the annotated `int` and `bool` values instead of string representations.
- Added current discovery and schema operations for Azure Automation, Azure Blob Storage, Azure Data Factory, Azure VM, Excel Online (Business), Microsoft Teams, and Microsoft Defender for Endpoint.

### Changed

- Generated async operations now document their arguments, return types,
  connector operation IDs, and `ConnectorException` failure contract.
- Generated connector clients are available as lazy exports from `azure.connectors`, with matching package type stubs for static analysis. Prefer concrete connector-module imports in applications.
- Kept async-only root clients, aligned with the .NET connector SDK. This intentionally diverges from the Azure SDK synchronous-client guideline without reverting keyword-only options, Azure Core errors, paging, or polling.
- Updated the 99 root async samples to use unsuffixed operation names; there is no duplicate synchronous sample catalog.
- Updated the generated API reference and CI validation for one async client catalog and one core runtime section.
- Made `azure-identity` a required runtime dependency so Azure Identity credentials and the shipped samples work with the default package installation.
- Updated all connector samples to match generated method signatures and added literal-type validation to the sample contract checks.
- Added focused success, route, request-body, response, and error coverage for newly generated operations.
- Clarified that Azure Functions SDK-type deserialization is owned by the Azure Functions connector extension rather than generated connector clients.

### Fixed

- **Raw string request bodies** — Azure Monitor Logs, Azure Queues, Azure Tables, Azure Cosmos DB, OneNote, Power BI, and Teams now send text as raw UTF-8 rather than JSON-quoted strings. Empty text stays empty, and OneNote section requests retain `text/plain`.
- **Scalar-map wire validation** — generated model fields reject nested objects, arrays, and undeclared nulls at construction and again during SDK serialization; declared null map entries stay in the JSON payload. Raw mapping inputs remain unrestricted. The pinned fixture also exercises generated-method dispatch against the merged async runtime with mocked network responses, not a live endpoint.
- **Jira continuation tokens**: Treat next-page tokens as opaque values rather than continuation URLs.
- **Initial polling URLs**: Resolve relative initial `Location` headers against the initiating request URL.
- **Sample pager consumption**: Iterate async pagers directly instead of treating them as response envelopes or awaiting pager construction.
- **Collection response contracts**: Mutation and action arrays execute eagerly and preserve their response envelopes instead of delaying the request behind a pager. Primitive read collections now expose `AsyncItemPaged[str]` rather than dictionary item types.
- **Finite polling delays**: Non-finite `Retry-After` values such as `Infinity`, `NaN`, and numeric overflow now use the finite default polling interval.
- **Collection paging classification**: Explicit pageable responses now infer omitted item properties and follow continuation fields present in the response schema. Bounded read envelopes select their primary array over auxiliary array metadata and expose Azure-guideline `list_*` operations returning `AsyncItemPaged`; mutation and action arrays execute eagerly under their action names.
- **Caller continuation isolation**: Caller-provided `by_page()` continuation URLs now pass through the same origin normalization as service-provided next links, preventing authenticated requests from being sent to an arbitrary host.
- **HTTP DELETE contracts** — generated operations now preserve declared success payloads and ordinary HTTP 404 errors regardless of verb. Only explicitly curated resource deletions, currently ARM deployment deletion, treat an already absent target as idempotent success.
- **Orderful transaction responses** — `list_transactions` now preserves and returns the runtime JSON payload despite the managed connector Swagger omitting its response schema.
- **Relative continuation URLs** — pagers now resolve bare relative continuation links against the current page URL, preserving nested resource paths.
- **Azure Core exception compatibility**: `ConnectorException` now derives from `HttpResponseError` and exposes the failed response status, reason, headers, and body while preserving connector-specific operation and path details.
- **Generation provenance**: record the exact generator revision and source metadata for the complete 99-connector async catalog in the pull request.
- **Request timeout enforcement**: Client-level and per-operation `timeout`
  configures Azure Core retry and transport deadlines. Async clients bound
  the complete network operation, including response loading and body reads.
  Blocking callbacks must bound their own execution. Zero and
  negative values disable SDK and transport deadlines.
- **Async transport compatibility**: Empty buffered responses now produce normal
  snapshots and connector errors without re-reading consumed streams. Injected
  transports receive only supported timeout options and close through their
  asynchronous lifecycle.
- **Default transport configuration**: Standard Azure Core transport options,
  including `connection_verify` and `connection_cert`, now configure the owned
  aiohttp transport instead of being ignored.
- **Explicit Azure Core policy chains**: `per_call_policies` and
  `per_retry_policies` now compose with an explicit `policies` chain instead of
  being silently discarded. Per-retry extensions require an `AsyncRetryPolicy`,
  while chains without retries no longer forward retry-only options to the
  transport.
- **Per-operation request controls**: Explicit headers and client request IDs now
  override client defaults without allowing default authorization or content-type
  headers to replace SDK-owned values.
- **Unsafe retry opt-in**: `retry_unsafe_http_methods=True` now includes custom
  extension methods as well as standard unsafe HTTP verbs.
- **Connector samples**: Samples now close caller-owned Azure credentials and use
  async iteration for pageable operations.
- Generated caller-supplied and internal-default query values escape reserved
  characters, including `/`, so paths, URLs, and collection values remain within
  their intended query parameters.
- **Microsoft Dataverse**: Corrected `create_attachment()` to accept GUID/string row IDs instead of integers.

## [0.5.0b1] - 2026-08-31

### Breaking Changes

- **Generated clients now use the asynchronous Azure Core pipeline** — every client requires a caller-owned `AsyncTokenCredential` or `AzureKeyCredential`. The legacy token-provider classes and `ConnectorClientOptions` have been removed; retry, timeout, transport, and policy settings are passed directly to the client. Operations also expose keyword-only `timeout`, `headers`, `client_request_id`, and `response_hook` controls.
- Regenerated Microsoft To Do request models now use the current contract names `CreateToDoList`, `CreateToDo`, and `UpdateToDo` instead of the deprecated `V2`-suffixed names. Its polling triggers are now available through `TRIGGER_OPERATIONS`, not callable client methods.
- Generated Python operation names now preserve Swagger `operationId` spelling by default while grouping acronym runs in snake_case. Connector-scoped corrections fix malformed Google Tasks and PDF.co operation names. This renames methods in DocuSign, GitHub, Google Tasks, PDF.co, Salesforce, SigningHub, Slack, Word Online (Business), and Zoho Sign.
- Regenerated Google Tasks and Slack trigger routes are available through `TRIGGER_OPERATIONS`, not callable client methods. Slack also no longer exposes the deprecated `create_group_async` operation.
- Regenerated Salesforce trigger routes are available through `TRIGGER_OPERATIONS`, not callable client methods. Salesforce bulk upload and generic HTTP request operations now accept raw `bytes` bodies instead of generated request models.
- Regenerated Office 365 Groups Mail, Planner, SMTP, and Yammer now expose current request and response model names instead of deprecated version-family sibling names. Their polling triggers are available through `TRIGGER_OPERATIONS`, not callable client methods.
- Regenerated Zoho Sign document operations now require integer request and document identifiers. `send_sign_request_async` and `update_document_async` retain string request identifiers.
- `UploadDocument.document_id` now represents the natural `document_id` wire field. Callers that used it for `documentId` must use `document_id_2` instead.
- Regenerated Azure Queues, DocuSign, Event Hubs, Microsoft Forms, SharePoint Online, and Microsoft Teams from the current managed connector contracts. Trigger routes are now exposed through `TRIGGER_OPERATIONS` instead of callable client methods, and deprecated DocuSign operations are no longer generated.
- Azure Event Hubs batch sends now require `partition_key`. Word Online (Business) template and PDF operations now require `source`, `drive`, and `file` identifiers.
- Regenerated contracts move trigger routes from callable methods to `TRIGGER_OPERATIONS` for GitHub, Jira, Office 365 Outlook, Office 365 Groups, Power BI, Service Bus, and Shifts. Microsoft Bookings no longer exposes the deprecated `create_appointment_async`, `update_appointment_async`, or `cancel_appointment_async` methods.
- Azure Digital Twins now supplies API version `2020-10-31` internally instead of accepting `api_version` on its public methods. Azure IoT Central schema methods now accept template and module identifiers; Azure Tables entity listing no longer accepts continuation-key parameters; Jira issue listing now accepts JQL and a next-page token; Office 365 Outlook and OneNote signatures now follow their current managed connector contracts.

### Changed

- Regenerated Microsoft To Do from its pinned managed connector contract using the current CodefulSdkGenerator, restoring Swagger wire-name metadata throughout the client. The unchanged Microsoft Teams and Shifts clients receive collision serializer coverage.
- Regenerated Office 365 Outlook, Office 365 Groups Mail, Pipedrive, Planner, Plumsail Documents, SharePoint Online, SMTP, and Yammer from pinned managed connector contracts using the current CodefulSdkGenerator.
- Regenerated Azure Queues, Azure Cosmos DB, DocuSign, DocuWare, Azure Event Hubs, Microsoft Forms, SharePoint Online, SigningHub, Microsoft Teams, and Word Online (Business) from the merged CodefulSdkGenerator contract updates.
- Binary request bodies for SharePoint file and attachment uploads, SigningHub document uploads, and Microsoft Teams HTTP requests are forwarded as raw bytes with `application/octet-stream`.
- Regenerated Azure AD, Azure Digital Twins, Azure Event Grid, Azure IoT Central, Azure Monitor Logs, Azure Queues, Azure Tables, Azure Cosmos DB, DocuSign, DocuWare, Azure Event Hubs, GitHub, Jira, Azure Data Explorer, Microsoft Bookings, Microsoft Forms, Office 365 Outlook, Office 365 Groups, OneNote, Pipedrive, Power BI, Service Bus, Shifts, SigningHub, Microsoft Teams, and Word Online (Business) with corrected root-schema handling.

### Fixed

- Microsoft Teams, Shifts, and Microsoft To Do models now preserve natural `id` and `@odata.id` properties together during wire serialization.
- Corrected eight malformed PDF.co method names: `p_d_f_search_text_async` to `pdf_search_text_async`, `p_d_f_from_x_l_s_x_l_s_x_async` to `pdf_from_xls_xlsx_async`, `p_d_f_un_searchable_async` to `pdf_unsearchable_async`, `x_l_sto_c_s_v_async` to `xls_to_csv_async`, `x_l_sto_h_t_m_l_async` to `xls_to_html_async`, `x_l_sto_j_s_o_n_async` to `xls_to_json_async`, `x_l_sto_t_x_t_async` to `xls_to_txt_async`, and `x_l_sto_x_m_l_async` to `xls_to_xml_async`.
- Current routes now bind to their exact current request definitions instead of deprecated version-family siblings. SharePoint Online also preserves both `/copyFile` and `/copyFileAsync` as distinct callable methods.
- Regenerated SigningHub so properties whose wire names normalize to the same Python identifier are preserved with distinct serializable fields.
- Generated string enums, integer enums, arrays, and `allOf` definitions now retain their Swagger JSON wire shapes instead of being emitted as dynamic object wrappers.
- **Azure Queues** (`azurequeues.py`): corrected the public `QueueMessage.next_visible_time` property while preserving the `TimeNextVisible` wire name, and added `dequeue_count` plus the nested queue-message response models.

### Added

- **Orderful** (`orderful.py`) connector client with unit tests and a sample
- **CloudConvert** (`cloudconvert.py`) connector client with unit tests and a sample
- **4 new connector clients** with unit tests and samples: Etsy, Elfsquad Data, Impexium, and Jedox OData Hub
- **9 new connector clients** with unit tests and samples: Eventbrite, Formstack Forms, Typeform, Ticketmaster, Seismic Planner, Way We Do, Meeting Room Map, StarRez REST V1, and Replicon
- Added current Salesforce external-ID and table metadata discovery operations.
- Added current managed connector discovery operations for Azure IoT Central device templates, Azure Monitor Logs time ranges, Azure Tables storage accounts, Azure Data Explorer query schemas, and Service Bus entities, system properties, queues, session options, topics, subscriptions, and subscription filters.
- **Zoho Sign** (`zohosign.py`) connector client with unit tests and a sample
- Discovery and schema operations from the latest Azure Event Hubs, SharePoint Online, Microsoft Teams, and Word Online (Business) contracts
- **Twitter** (`twitter.py`) connector client with unit tests and samples
- **WordPress** (`wordpress.py`) connector client with unit tests and samples
- **Plivo** (`plivo.py`) connector client with unit tests and samples
- **Rev.ai** (`revai.py`) connector client with unit tests and samples
- **Starmind** (`starmind.py`) connector client with unit tests and samples
- **Tallyfy** (`tallyfy.py`) connector client with unit tests and samples
- **TextRequest** (`textrequest.py`) connector client with unit tests and samples
- **Trello** (`trello.py`) connector client with unit tests and samples
- **ClickSend SMS** (`clicksendsms.py`) connector client with unit tests and samples
- **Campfire** (`campfire.py`) connector client with unit tests and samples
- **Webex** (`webex.py`) connector client with unit tests and samples
- **SendGrid** (`sendgrid.py`) connector client with unit tests and samples
- **Mailchimp** (`mailchimp.py`) connector client with unit tests and samples
- **Projectplace** (`projectplace.py`) connector client with unit tests and samples
- **Monday.com** (`monday.py`) connector client with unit tests and samples
- **Freshservice** (`freshservice.py`) connector client with unit tests and samples
- **Infusionsoft (Keap)** (`infusionsoft.py`) connector client with unit tests and samples
- **Insightly** (`insightly.py`) connector client with unit tests and samples

## [0.4.0b1] - 2026-07-27

### Added

- **DocuWare** (`docuware.py`) connector client with unit tests and samples
- **SigningHub** (`signinghub.py`) connector client with unit tests and samples
- **Pipedrive** (`pipedrive.py`) connector client with unit tests and samples
- **Zendesk** (`zendesk.py`) connector client with unit tests and samples
- **SQL Server** (`sql.py`) connector client with unit tests and samples
- **Plumsail Documents** (`plumsail.py`) connector client with unit tests and samples
- **PDF.co** (`pdfco.py`) connector client with unit tests and samples
- **Fin & Ops Apps (Dynamics 365)** (`dynamicsax.py`) connector client with unit tests and samples
- **Cloudmersive Document Conversion** (`cloudmersiveconvert.py`) connector client with unit tests and samples
- **Azure IoT Central** (`azureiotcentral.py`) connector client with unit tests and samples
- **Azure Event Grid** (`azureeventgrid.py`) connector client with unit tests and samples
- **Universal Print** (`universalprint.py`) connector client with unit tests and samples
- **GitHub** (`github.py`) connector client with unit tests and samples
- **Slack** (`slack.py`) connector client with unit tests and samples
- **Jira** (`jira.py`) connector client with unit tests and samples
- **Power BI** (`powerbi.py`) connector client with unit tests and samples
- **Microsoft Forms** (`microsoftforms.py`) connector client with unit tests and samples
- **Microsoft To Do** (`todo.py`) connector client with unit tests and samples
- **Shifts** (`shifts.py`) connector client with unit tests and samples
- **DocuSign** (`docusign.py`) connector client with unit tests and samples
- **Salesforce** (`salesforce.py`) connector client with unit tests and samples
- **Yammer** (`yammer.py`) connector client with unit tests and samples
- **Planner** (`planner.py`) connector client with unit tests and samples
- **OneNote** (`onenote.py`) connector client with unit tests and samples
- **Office 365 Groups** (`office365groups.py`) connector client with unit tests and samples
- **Microsoft Bookings** (`microsoftbookings.py`) connector client with unit tests and samples
- **Azure Key Vault** (`keyvault.py`) connector client with unit tests and samples
- **Azure VM** (`azurevm.py`) connector client with unit tests and samples
- **Azure Digital Twins** (`azuredigitaltwins.py`) connector client with unit tests and samples
- **Azure Data Factory** (`azuredatafactory.py`) connector client with unit tests and samples
- **Azure Automation** (`azureautomation.py`) connector client with unit tests and samples
- **Azure Monitor Logs** (`azuremonitorlogs.py`) connector client with unit tests and samples
- **Box** (`box.py`) connector client with unit tests and samples
- **Dropbox** (`dropbox.py`) connector client with unit tests and samples
- **Google Calendar** (`googlecalendar.py`) connector client with unit tests and samples
- **Google Drive** (`googledrive.py`) connector client with unit tests and samples
- **Google Tasks** (`googletasks.py`) connector client with unit tests and samples
- **Excel Online** (`excelonline.py`) connector client with unit tests and samples
- **OneDrive for Business** (`onedriveforbusiness.py`) connector client with unit tests and samples
- **FTP** (`ftp.py`) connector client with unit tests and samples
- **RSS** (`rss.py`) connector client with unit tests and samples
- **Office 365 Groups Mail** (`office365groupsmail.py`) connector client with unit tests and samples

### Fixed

- **Microsoft Dataverse** (`commondataservice.py`): path parameters are now double URL-encoded so values containing reserved characters (for example the `://` in an environment/organization URL used as the `dataset` segment) survive apihub gateway routing. Previously these segments were single-encoded and could be mis-routed. Fix applied in the CodefulSdkGenerator and regenerated; added regression tests covering encoding of the `dataset`, `table`, and `id` segments.
- **Microsoft Dataverse** (`commondataservice.py`): regenerated with the corrected CodefulSdkGenerator so curated internal operations are retained. The client now exposes all 22 operations at parity with the .NET SDK (previously 11), adding attachment, association/disassociation, collection-relationship, option-set/multi-select metadata, delete, and pagination methods. Added unit tests covering the new operations.
- **Microsoft Dataverse** (`commondataservice.py`): `get_next_page_async` now returns the page payload (`dict[str, Any] | None`) instead of discarding it as `None`, so pagination via `nextLink` is usable and at parity with the .NET `GetNextPageAsync`. Operations whose swagger omits a response schema now honor the per-operation response-type override in the Python generator path. Fix applied in the CodefulSdkGenerator and regenerated; added tests covering the returned payload and the trigger-operation registry.

## [0.3.0b2] - 2026-06-04

### Added

- **13 new connector clients** with unit tests and samples:
  - ARM (Azure Resource Manager), Azure AD, Azure Cosmos DB, Azure Event Hubs, Azure Queues, Azure Tables, Excel Online (Business), Microsoft Dataverse, Microsoft Defender ATP, Outlook, Service Bus, SMTP, Word Online (Business)

### Changed

- **Comprehensive error handling improvements** across 14 connector clients:
  - Added error handling tests for all HTTP operations (4xx/5xx responses)
  - Fixed variable shadowing in `outlook.py` and `office365.py` (`respond_to_event_async`)
  - Fixed incorrect `ConnectorException` signature in `teams.py` (2 methods)

## [0.2.0b2] - 2026-05-13

### Added

- **OneDrive for Business** (`onedrive.py`) connector client with 30+ methods for file operations, sharing, tags, and triggers
- **Office 365 SDK type bindings**: Added 3 new typed response classes for improved deserialization
  - `ClientReceiveMessage.from_json()` — Parse email messages from trigger callbacks
  - `GraphClientReceiveMessage.from_json()` — Parse Graph API email responses
  - `GraphCalendarEventListWithActionType.from_json()` — Parse calendar event responses

### Changed

- **Regenerated connector clients** based on latest contract changes
  - Updated binary content methods to use `response.text.encode('latin-1')` pattern
  - Removed deprecated SharePoint methods no longer in contract

### Fixed
- **Rename Package Metadata**: renamed package metadata from Logic Apps to Azure Connectors branding, removed logic-apps keyword.
- **`TriggerCallbackBody[T]` now handles both batch and single-item callback shapes** — Connector Namespace delivers trigger callbacks in two shapes depending on the trigger configuration's splitOn setting: batch `{"body":{"value":[...]}}` and single-item `{"body":{...item...}}`. The new `from_dict()` factory methods on `TriggerCallbackPayload` and `TriggerCallbackBody` transparently normalize both shapes into `body.value` as a list, preventing silent zero-item processing when splitOn is enabled. Use `TriggerCallbackPayload.from_dict(data)` to parse callback payloads that may arrive in either shape.

## [0.2.0b1] - 2026-05-13

### Added

- **Azure Blob Storage** (`azureblob.py`) connector client and samples
- **IBM MQ** (`mq.py`) connector client and samples
- **Office 365 Users** (`office365users.py`) connector client and samples
- Microsoft Graph Groups and Users samples (`sample_connector_usage_ms_graph_groups_and_users.py`)

### Changed

- Renamed `msgraph` to `msgraphgroupsanduser` to match the official connector API name

## [0.1.0dev2] - 2026-04-23

### Added

- Microsoft Graph (msgraphgroupsanduser) generated typed client with 46 tests
- Comprehensive unit tests for SDK core components (110 tests)
  - Token provider tests (AzureIdentityTokenProvider, ManagedIdentityTokenProvider, ConnectionStringTokenProvider)
  - HTTP client tests with retry logic and exponential backoff
  - Client base, exceptions, options, and trigger payload tests
- GitHub Actions CI/CD workflows for Python (pytest, flake8, build)
- PyPI release workflow with version management

### Changed

- Fixed all flake8 linting errors across SDK codebase
- Updated package exports to include all connector clients
- Improved test coverage to 75% overall (305 tests total)

## [0.1.0dev1] - 2026-04-20

### Added

- Initial Python SDK release with core abstractions
  - `ConnectorClientBase` — Abstract base for all connector clients
  - `TokenProvider` interface with three implementations:
    - `ManagedIdentityTokenProvider` — Azure managed identity support
    - `AzureIdentityTokenProvider` — Wraps Azure Identity credentials
    - `ConnectionStringTokenProvider` — API key / connection string support
  - `ConnectorHttpClient` — HTTP pipeline with configurable retry, exponential backoff
  - `ConnectorClientOptions` — Configuration for timeouts, retries, backoff
  - `ConnectorException` — Typed exceptions with response body truncation
  - `TriggerCallbackPayload` — Generic types for Connector Namespace trigger integration
- Generated connector clients (auto-generated from Logic Apps swagger):
  - **Office 365 Outlook** (`office365.py`) — 53 methods, 41 tests, 79% coverage
  - **SharePoint Online** (`sharepointonline.py`) — 45 methods, 44 tests, 57% coverage
  - **Microsoft Teams** (`teams.py`) — 49 methods, 27 tests passing, 73% coverage
  - **Azure Data Explorer** (`kusto.py`) — 6 methods, 37 tests, 98% coverage
- Async/await support throughout (built on `aiohttp`)
- Type hints and dataclass models for all API operations
- Comprehensive test suite:
  - Connector tests: 149 tests (131 passing, 18 skipped)
  - SDK component tests: 110 tests (all passing)
  - Test fixtures and mocking infrastructure
- Sample code for Office 365, SharePoint, Teams, and Kusto
- Setup script for creating Connector Namespace connections (`Setup-Connection.ps1`)
- Documentation:
  - README with quick start examples
  - Connection setup guide (`docs/connection-setup.md`)
  - Test documentation (`tests/README.md`)
  - Contributing guidelines

### Development Infrastructure

- Python 3.10+ support (tested on 3.10, 3.11, 3.12, 3.13)
- pytest with async support and coverage reporting
- flake8 linting with 79-character line limit
- Type checking configuration
- EditorConfig and VSCode settings
- Pyproject.toml packaging configuration

[Unreleased]: https://github.com/Azure/connectors-python-sdk/compare/1.2.0...HEAD
[1.2.0]: https://github.com/Azure/connectors-python-sdk/compare/8626100e6fe94c894e412539136fdef7f0b1020f...1.2.0
[1.1.0]: https://github.com/Azure/connectors-python-sdk/compare/74b7da6f484c18950cdfd3593568e38ad78bd766...1.1.0
[1.0.0]: https://github.com/Azure/connectors-python-sdk/compare/0.5.0b1...1.0.0
[0.5.0b1]: https://github.com/Azure/connectors-python-sdk/compare/0.4.0b1...0.5.0b1
[0.4.0b1]: https://github.com/Azure/connectors-python-sdk/compare/0.3.0b2...0.4.0b1
[0.3.0b2]: https://github.com/Azure/connectors-python-sdk/compare/0.2.0b2...0.3.0b2
[0.2.0b2]: https://github.com/Azure/Connectors-Python-SDK/compare/v0.1.0b1...v0.2.0b2
[0.2.0b1]: https://github.com/Azure/Connectors-Python-SDK/compare/v0.1.0dev2...v0.2.0b1
[0.1.0dev2]: https://github.com/Azure/Connectors-Python-SDK/compare/v0.1.0dev1...v0.1.0dev2
[0.1.0dev1]: https://github.com/Azure/Connectors-Python-SDK/releases/tag/v0.1.0dev1
