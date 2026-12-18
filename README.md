[![CI](https://dev.azure.com/azfunc/public/_apis/build/status%2Fazure%2Fconnectors-python-sdk%2Fpython-connectors.public?repoName=Azure%2Fconnectors-python-sdk&branchName=main)](https://dev.azure.com/azfunc/public/_build/latest?definitionId=1724&repoName=Azure%2Fconnectors-python-sdk&branchName=main)
[![PyPI version](https://badge.fury.io/py/azure-connectors.svg)](https://badge.fury.io/py/azure-connectors)
[![Python versions](https://img.shields.io/pypi/pyversions/azure-connectors.svg)](https://pypi.org/project/azure-connectors/)
[![API documentation](https://img.shields.io/badge/docs-API_reference-005a9e.svg)](https://azure.github.io/connectors-python-sdk/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

# Azure Connectors Python SDK

Type-safe Python clients for [Azure connectors](https://learn.microsoft.com/connectors/connector-reference/) — call Office 365, SharePoint, Teams, Dataverse, and 1,000+ connectors directly from Azure Functions and other Python apps.

> [!NOTE]
> **1.1.0: Azure Identity is optional**
>
> If your app uses Azure Identity credentials, install `azure-identity` separately.
> See the [1.1.0 release notes](CHANGELOG.md#110---2026-12-14).

**Unreleased catalog expansion:** This branch adds 1,346 generated async clients,
bringing the catalog to 1,449 package-root exports. The 103 entries in the
validated-connector table below retain their existing validation status; newly
generated clients have not been independently tested against live services.

The published 1.1.0 package includes 103 async connector clients for Python
3.10+. If you're upgrading from a preview, see the
[1.0.0 release notes](CHANGELOG.md#100---2026-11-16),
[API migration guide](docs/migration-sync-aio.md), and
[generated naming migration](docs/naming-migration.md).
SDK releases do not change the availability, permissions, or service limits of
the Azure connector resources and services your app uses.

## Why This SDK?

Azure provides a rich ecosystem of [managed connectors](https://learn.microsoft.com/connectors/connector-reference/) that bridge your code to SaaS services, PaaS resources, and on-premises systems. Originally powering Azure Logic Apps and Power Automate, these connectors are now available as **standalone, strongly-typed Python clients** for any Python application — no workflow service required.

- **Async-only clients** — Import clients from `azure.connectors.<connector>`; there is no synchronous mirror
- **Type-safe operations** — Unsuffixed async operations expose type hints and comprehensive docstrings
- **Authentication** — Accepts Azure Core async token and API key credentials
- **Resilient HTTP** — Configurable retries with exponential backoff for safe HTTP methods; unsafe methods make one attempt by default
- **1,000+ connectors** — Any Azure managed connector available via API Hub can be generated

> **Note:** This is the Python SDK. [.NET](https://github.com/Azure/Connectors-NET-SDK) and [Node.js](https://github.com/Azure/Connectors-NodeJS-SDK) SDKs are also available. A Java SDK is planned in collaboration with the Azure Functions team.

## How It Works

```text
┌─────────────────────────────────────┐
│  Your Azure Function / Python App   │
│                                     │
│  async with Office365Client(...):   │
│      await client.send_email(...)   │
└──────────────┬──────────────────────┘
               │
               ▼
┌─────────────────────────────────────┐
│   Generated Connector Clients       │
│   (async clients in root modules)  │
│                                     │
│  • Matching unsuffixed operations   │
│  • Shared models from Swagger       │
│  • Docstrings from connector meta   │
└──────────────┬──────────────────────┘
               │ depends on
               ▼
┌─────────────────────────────────────┐
│   Azure Connectors Python SDK       │
│   azure.connectors.sdk              │
│                                     │
│  • Azure Core credentials          │
│  • ConnectorHttpClient + retry      │
│  • ConnectorClientBase              │
└─────────────────────────────────────┘
```

## Installation

Install from PyPI:

```bash
pip install azure-connectors
```

The examples below use Azure Identity credentials. Install the package separately:

```bash
pip install azure-identity
```

Or install with development dependencies:

```bash
pip install azure-connectors[dev]
```

## Quick Start

### Example: Send an email

```python
from azure.identity.aio import DefaultAzureCredential

from azure.connectors.office365 import Office365Client, SendEmailInput


async def send_email_example():
    connection_url = "https://example.azure.com/connections/office365"

    async with DefaultAzureCredential() as credential:
        async with Office365Client(connection_url, credential) as client:
            await client.send_email(
                input=SendEmailInput(
                    to="recipient@example.com",
                    subject="Hello from Python SDK",
                    body="<p>Sent with the Azure Connectors Python SDK.</p>",
                )
            )
```

### Example: List SharePoint items asynchronously

```python
from azure.identity.aio import DefaultAzureCredential

from azure.connectors.sharepoint_online import SharePointOnlineClient


async def list_sharepoint_items():
    connection_url = "https://example.azure.com/connections/sharepointonline"

    async with DefaultAzureCredential() as credential:
        async with SharePointOnlineClient(connection_url, credential) as client:
            items = [
                item
                async for item in client.list_items(
                    dataset="https://contoso.sharepoint.com/sites/MySite",
                    table="MyList",
                )
            ]

    for item in items:
        print(f"Item: {item.get('Title')}")
```

### Example: Post a Teams message

```python
from azure.identity.aio import DefaultAzureCredential

from azure.connectors.teams import TeamsClient
from azure.connectors.teams import DynamicPostMessageRequest


async def post_teams_message():
    connection_url = "https://example.azure.com/connections/teams"

    async with DefaultAzureCredential() as credential:
        async with TeamsClient(connection_url, credential) as client:
            await client.post_message_to_conversation(
                input=DynamicPostMessageRequest(
                    additional_properties={
                        "body": {
                            "content": "Hello from Python!",
                            "contentType": "text",
                        }
                    }
                ),
                poster="User",
                location="19:channel-id",
            )
```

### Example: Wait for a long-running Kusto query

Long-running operations use an Azure SDK-style `begin_*` method. Keep the
client open until the poller reaches its terminal response:

```python
from azure.identity.aio import DefaultAzureCredential

from azure.connectors.kusto import KustoClient, QueryAndListSchema


async def run_kusto_query():
    connection_url = "https://example.azure.com/connections/kusto"

    async with DefaultAzureCredential() as credential:
        async with KustoClient(connection_url, credential) as client:
            poller = await client.begin_list_kusto_results(
                input=QueryAndListSchema(
                    cluster="https://contoso.kusto.windows.net",
                    db="Samples",
                    csl="StormEvents | take 5",
                )
            )
            return await poller.result()
```

Await the `begin_*` method to create an `AsyncLROPoller`, then
`await poller.result()` waits for completion. See the
[long-running operations guide](docs/long-running-operations.md).

### Multipart file uploads

Cloudmersive Convert, DocuWare, and Zoho Sign expose multipart operations.
Pass file bytes directly, or use `MultipartFile` to set the filename and media
type. The client sends file bytes in MIME parts, not as JSON or base64.

```python
from azure.identity.aio import DefaultAzureCredential

from azure.connectors.cloudmersive_convert import CloudmersiveConvertClient
from azure.connectors.sdk import MultipartFile


async def convert_file(connection_url: str, file_content: bytes) -> bytes:
    async with DefaultAzureCredential() as credential:
        async with CloudmersiveConvertClient(connection_url, credential) as client:
            return await client.convert_document_autodetect_to_pdf(
                MultipartFile(file_content, "source.doc", "application/msword")
            )
```

Plain bytes use the filename `blob` and media type `application/octet-stream`.
Optional form fields remain keyword-only. The SDK buffers multipart bodies
before dispatch, preserving the existing authentication, timeout, response-hook,
and retry-safety behavior.

### Retry safety

By default, `GET`, `HEAD`, `OPTIONS`, and `TRACE` use the configured retry settings. `POST`, `PUT`, `PATCH`, `DELETE`, and other methods make one attempt after a transient response or transport error because the connector may already have completed the side effect.

Only opt in when the connector operation can tolerate replay, preferably with a service-supported idempotency key or deduplication:

```python
from azure.identity.aio import DefaultAzureCredential

from azure.connectors.teams import TeamsClient


async def use_teams_client(connection_url: str):
    async with DefaultAzureCredential() as credential:
        async with TeamsClient(
            connection_url,
            credential,
            max_retry_attempts=3,
            retry_unsafe_http_methods=True,
        ) as client:
            print(client.connector_name)
```

`max_retry_attempts`, timeout, and backoff settings govern eligible retries. This is the same [cross-language retry-safety contract](https://github.com/Azure/Connectors-NET-SDK/blob/main/docs/retry-safety.md) as the .NET and Node.js SDKs.

## Validated Connectors

The following connectors have been generated and validated with comprehensive test coverage:

| Connector | Package | Status | Coverage |
|-----------|---------|--------|----------|
| **ARM (Azure Resource Manager)** | `azure.connectors.arm` | ✅ Complete | 🔄 SDK Generated |
| **Azure AD** | `azure.connectors.azure_ad` | ✅ Complete | 🔄 SDK Generated |
| **Azure Automation** | `azure.connectors.azure_automation` | ✅ Complete | 🔄 SDK Generated |
| **Azure Blob Storage** | `azure.connectors.azure_blob` | ✅ Complete | ✅ E2E Validated |
| **Azure Cosmos DB** | `azure.connectors.documentdb` | ✅ Complete | 🔄 SDK Generated |
| **Azure Data Explorer** | `azure.connectors.kusto` | ✅ Complete | ✅ E2E Validated |
| **Azure Data Factory** | `azure.connectors.azure_data_factory` | ✅ Complete | 🔄 SDK Generated |
| **Azure DevOps (VSTS)** | `azure.connectors.visual_studio_team_services` | ✅ Complete | 🔄 SDK Generated |
| **Azure Digital Twins** | `azure.connectors.azure_digital_twins` | ✅ Complete | 🔄 SDK Generated |
| **Azure Event Grid** | `azure.connectors.azure_event_grid` | ✅ Complete | 🔄 SDK Generated |
| **Azure Event Hubs** | `azure.connectors.event_hubs` | ✅ Complete | 🔄 SDK Generated |
| **Azure IoT Central** | `azure.connectors.azure_iot_central` | ✅ Complete | 🔄 SDK Generated |
| **Azure Key Vault** | `azure.connectors.key_vault` | ✅ Complete | 🔄 SDK Generated |
| **Azure Monitor Logs** | `azure.connectors.azure_monitor_logs` | ✅ Complete | 🔄 SDK Generated |
| **Azure Queues** | `azure.connectors.azure_queues` | ✅ Complete | 🔄 SDK Generated |
| **Azure Tables** | `azure.connectors.azure_tables` | ✅ Complete | 🔄 SDK Generated |
| **Azure VM** | `azure.connectors.azure_vm` | ✅ Complete | 🔄 SDK Generated |
| **Box** | `azure.connectors.box` | ✅ Complete | 🔄 SDK Generated |
| **Campfire** | `azure.connectors.campfire` | ✅ Complete | 🔄 SDK Generated |
| **ClickSend SMS** | `azure.connectors.clicksend_sms` | ✅ Complete | 🔄 SDK Generated |
| **CloudConvert** | `azure.connectors.cloudconvert` | ✅ Complete | 🔄 SDK Generated |
| **Cloudmersive Document Conversion** | `azure.connectors.cloudmersive_convert` | ✅ Complete | 🔄 SDK Generated |
| **Dataflows (Power Query)** | `azure.connectors.dataflows` | ✅ Complete | 🔄 SDK Generated |
| **DataFlows SMS** | `azure.connectors.dataflows_sms` | ✅ Complete | 🔄 SDK Generated |
| **Docusign** | `azure.connectors.docusign` | ✅ Complete | 🔄 SDK Generated |
| **DocuWare** | `azure.connectors.docuware` | ✅ Complete | 🔄 SDK Generated |
| **Dropbox** | `azure.connectors.dropbox` | ✅ Complete | 🔄 SDK Generated |
| **Elfsquad Data** | `azure.connectors.elfsquad_data` | ✅ Complete | 🔄 SDK Generated |
| **Etsy** | `azure.connectors.etsy` | ✅ Complete | 🔄 SDK Generated |
| **Eventbrite** | `azure.connectors.eventbrite` | ✅ Complete | 🔄 SDK Generated |
| **Excel Online** | `azure.connectors.excel_online` | ✅ Complete | 🔄 SDK Generated |
| **Excel Online (Business)** | `azure.connectors.excel_online_business` | ✅ Complete | 🔄 SDK Generated |
| **Fin & Ops Apps (Dynamics 365)** | `azure.connectors.dynamics_ax` | ✅ Complete | 🔄 SDK Generated |
| **Formstack Forms** | `azure.connectors.formstack_forms` | ✅ Complete | 🔄 SDK Generated |
| **Freshservice** | `azure.connectors.freshservice` | ✅ Complete | 🔄 SDK Generated |
| **FTP** | `azure.connectors.ftp` | ✅ Complete | 🔄 SDK Generated |
| **GitHub** | `azure.connectors.github` | ✅ Complete | 🔄 SDK Generated |
| **Google Calendar** | `azure.connectors.google_calendar` | ✅ Complete | 🔄 SDK Generated |
| **Google Drive** | `azure.connectors.google_drive` | ✅ Complete | 🔄 SDK Generated |
| **Google Tasks** | `azure.connectors.google_tasks` | ✅ Complete | 🔄 SDK Generated |
| **IBM MQ** | `azure.connectors.mq` | ✅ Complete | ✅ E2E Validated |
| **Impexium** | `azure.connectors.impexium` | ✅ Complete | 🔄 SDK Generated |
| **Infusionsoft (Keap)** | `azure.connectors.infusionsoft` | ✅ Complete | 🔄 SDK Generated |
| **Insightly** | `azure.connectors.insightly` | ✅ Complete | 🔄 SDK Generated |
| **Jedox OData Hub** | `azure.connectors.jedox_odata_hub` | ✅ Complete | 🔄 SDK Generated |
| **Jira** | `azure.connectors.jira` | ✅ Complete | 🔄 SDK Generated |
| **Mailchimp** | `azure.connectors.mailchimp` | ✅ Complete | 🔄 SDK Generated |
| **Meeting Room Map** | `azure.connectors.meeting_room_map` | ✅ Complete | 🔄 SDK Generated |
| **Microsoft Bookings** | `azure.connectors.microsoft_bookings` | ✅ Complete | 🔄 SDK Generated |
| **Microsoft Dataverse** | `azure.connectors.common_data_service` | ✅ Complete | 🔄 SDK Generated |
| **Microsoft Defender ATP** | `azure.connectors.wdatp` | ✅ Complete | 🔄 SDK Generated |
| **Microsoft Forms** | `azure.connectors.microsoft_forms` | ✅ Complete | 🔄 SDK Generated |
| **Microsoft Graph** | `azure.connectors.ms_graph_groups_and_users` | ✅ Complete | ✅ E2E Validated |
| **Microsoft Teams** | `azure.connectors.teams` | ✅ Complete | ✅ E2E Validated |
| **Microsoft To Do** | `azure.connectors.todo` | ✅ Complete | 🔄 SDK Generated |
| **Monday.com** | `azure.connectors.monday` | ✅ Complete | 🔄 SDK Generated |
| **Office 365 Groups** | `azure.connectors.office365_groups` | ✅ Complete | 🔄 SDK Generated |
| **Office 365 Groups Mail** | `azure.connectors.office365_groups_mail` | ✅ Complete | 🔄 SDK Generated |
| **Office 365 Outlook** | `azure.connectors.office365` | ✅ Complete | ✅ E2E Validated |
| **Office 365 Users** | `azure.connectors.office365_users` | ✅ Complete | ✅ E2E Validated |
| **OneDrive (Personal)** | `azure.connectors.onedrive` | ✅ Complete | 🔄 SDK Generated |
| **OneDrive for Business** | `azure.connectors.onedrive_for_business` | ✅ Complete | 🔄 SDK Generated |
| **OneNote** | `azure.connectors.onenote` | ✅ Complete | 🔄 SDK Generated |
| **Orderful** | `azure.connectors.orderful` | ✅ Complete | 🔄 SDK Generated |
| **Outlook.com** | `azure.connectors.outlook` | ✅ Complete | 🔄 SDK Generated |
| **PDF.co** | `azure.connectors.pdf_co` | ✅ Complete | 🔄 SDK Generated |
| **Pipedrive** | `azure.connectors.pipedrive` | ✅ Complete | 🔄 SDK Generated |
| **Planner** | `azure.connectors.planner` | ✅ Complete | 🔄 SDK Generated |
| **Plivo** | `azure.connectors.plivo` | ✅ Complete | 🔄 SDK Generated |
| **Plumsail Documents** | `azure.connectors.plumsail` | ✅ Complete | 🔄 SDK Generated |
| **Power BI** | `azure.connectors.power_bi` | ✅ Complete | 🔄 SDK Generated |
| **ProjectPlace** | `azure.connectors.projectplace` | ✅ Complete | 🔄 SDK Generated |
| **Replicon** | `azure.connectors.replicon` | ✅ Complete | 🔄 SDK Generated |
| **Rev.ai** | `azure.connectors.rev_ai` | ✅ Complete | 🔄 SDK Generated |
| **RSS** | `azure.connectors.rss` | ✅ Complete | 🔄 SDK Generated |
| **Salesforce** | `azure.connectors.salesforce` | ✅ Complete | 🔄 SDK Generated |
| **Seismic Planner** | `azure.connectors.seismic_planner` | ✅ Complete | 🔄 SDK Generated |
| **SendGrid** | `azure.connectors.sendgrid` | ✅ Complete | 🔄 SDK Generated |
| **Service Bus** | `azure.connectors.service_bus` | ✅ Complete | 🔄 SDK Generated |
| **ServiceNow** | `azure.connectors.servicenow` | ✅ Complete | 🔄 SDK Generated |
| **SharePoint Online** | `azure.connectors.sharepoint_online` | ✅ Complete | ✅ E2E Validated |
| **Shifts** | `azure.connectors.shifts` | ✅ Complete | 🔄 SDK Generated |
| **SigningHub** | `azure.connectors.signinghub` | ✅ Complete | 🔄 SDK Generated |
| **Slack** | `azure.connectors.slack` | ✅ Complete | 🔄 SDK Generated |
| **SMTP** | `azure.connectors.smtp` | ✅ Complete | 🔄 SDK Generated |
| **SQL Server** | `azure.connectors.sql` | ✅ Complete | 🔄 SDK Generated |
| **Starmind** | `azure.connectors.starmind` | ✅ Complete | 🔄 SDK Generated |
| **StarRez REST V1** | `azure.connectors.starrez_rest_v1` | ✅ Complete | 🔄 SDK Generated |
| **Tallyfy** | `azure.connectors.tallyfy` | ✅ Complete | 🔄 SDK Generated |
| **TextRequest** | `azure.connectors.text_request` | ✅ Complete | 🔄 SDK Generated |
| **Ticketmaster** | `azure.connectors.ticketmaster` | ✅ Complete | 🔄 SDK Generated |
| **Trello** | `azure.connectors.trello` | ✅ Complete | 🔄 SDK Generated |
| **Twitter** | `azure.connectors.twitter` | ✅ Complete | 🔄 SDK Generated |
| **Typeform** | `azure.connectors.typeform` | ✅ Complete | 🔄 SDK Generated |
| **Universal Print** | `azure.connectors.universal_print` | ✅ Complete | 🔄 SDK Generated |
| **Way We Do** | `azure.connectors.way_we_do` | ✅ Complete | 🔄 SDK Generated |
| **Webex** | `azure.connectors.webex` | ✅ Complete | 🔄 SDK Generated |
| **Word Online (Business)** | `azure.connectors.word_online_business` | ✅ Complete | 🔄 SDK Generated |
| **WordPress** | `azure.connectors.wordpress` | ✅ Complete | 🔄 SDK Generated |
| **Yammer** | `azure.connectors.yammer` | ✅ Complete | 🔄 SDK Generated |
| **Zendesk** | `azure.connectors.zendesk` | ✅ Complete | 🔄 SDK Generated |
| **Zoho Sign** | `azure.connectors.zoho_sign` | ✅ Complete | 🔄 SDK Generated |
| **Zoho ZeptoMail** | `azure.connectors.zeptomail` | ✅ Complete | 🔄 SDK Generated |

**Validated connectors:** 103 of 1,449 generated clients (additional clients are not live-validated).

See [ROADMAP.md](ROADMAP.md) for planned connector additions and [tests/README.md](tests/README.md) for detailed test coverage.

## Authentication

Generated clients require a caller-owned Azure Core credential.

### Managed Identity

```python
from azure.identity.aio import ManagedIdentityCredential

from azure.connectors.office365 import Office365Client


async def use_managed_identity(connection_url: str):
    async with ManagedIdentityCredential() as credential:
        async with Office365Client(connection_url, credential) as client:
            print(client.connector_name)
```

Pass `client_id="your-client-id"` to `ManagedIdentityCredential` for a user-assigned identity.

### Azure Identity Credentials

Clients accept caller-owned `AsyncTokenCredential` implementations:

```python
from azure.identity.aio import DefaultAzureCredential

from azure.connectors.office365 import Office365Client

credential = DefaultAzureCredential()
client = Office365Client(connection_url, credential)
```

The caller owns the credential and must close it. Prefer `async with` for both
the credential and client, as shown in the quick start.

### API Key

```python
from azure.core.credentials import AzureKeyCredential

from azure.connectors.office365 import Office365Client

credential = AzureKeyCredential("your-api-key")
client = Office365Client(connection_url, credential)
```

## Configuration Options

Pass retry, timeout, transport, and Azure Core policy settings directly to the generated client:

```python
client = Office365Client(
    connection_url,
    credential,
    timeout=60.0,
    max_retry_attempts=5,
    use_exponential_backoff=True,
    initial_retry_delay_seconds=1.0,
)
```

The client-level `timeout` sets a total network budget for each request, including
retries, response loading, and body reads. Each generated operation also accepts
keyword-only `timeout`, `headers`, `client_request_id`, and `response_hook`
request controls; the operation-level `timeout` overrides that total budget for
one operation. Set either timeout to zero or a negative value to disable SDK and transport
deadlines for the selected requests.

Clients accept Azure Core `AsyncHttpTransport` implementations and close injected
transports asynchronously; callers retain ownership of credentials. The SDK
applies transport-specific timeout options only when supported. Blocking callbacks
must bound their own execution; the SDK cannot interrupt them. `per_call_policies`
and `per_retry_policies` compose with the default or an explicit `policies` chain.
Per-retry extensions require `AsyncRetryPolicy`.

## Project Structure

```text
azure-connectors/
├── src/azure/connectors/
│   ├── sdk/                    # Azure Core runtime infrastructure
│   │   ├── client_base.py      # Base connector client
│   │   ├── http_client.py      # Async pipeline and retry policies
│   │   ├── response.py         # Immutable response hook contracts
│   │   └── exceptions.py       # Exception types
│   ├── office365.py            # Async client and models
│   ├── sharepoint_online.py    # SharePoint generated client
│   └── teams.py                # Teams generated client
├── tests/                      # Comprehensive test suite
├── samples/                    # Usage examples
└── docs/                       # Additional documentation
```

See [Migrate to unsuffixed async operations](docs/migration-sync-aio.md) for the
breaking changes from the earlier preview. Async-only is an intentional
divergence from the Azure SDK synchronous-client guideline, aligned with the
.NET connector SDK. This does not restore the old API: keyword-only options,
Azure Core errors, `AsyncItemPaged`, and `AsyncLROPoller` remain.

## SDK-Type Bindings for Azure Functions

The SDK supports **SDK-type bindings** for Python Function apps, allowing functions to bind to and return rich, strongly-typed objects instead of raw JSON payloads. This enables cleaner code and better IDE support with type hints.

### Example: Receiving Email Messages

Use the Azure Functions connector extension's SDK type annotation. The
extension converter normalizes the trigger payload and returns generated Azure
Connectors SDK models:

```python
import azure.functions as func
import azurefunctions.extensions.connectors.office365 as office365

app = func.FunctionApp()


@app.connector_trigger(arg_name="messages")
def process_emails(
    messages: list[office365.ClientReceiveMessage],
) -> None:
    for message in messages:
        print(message.from_)
        print(message.subject)
```

Generated connector models intentionally do not provide `from_json()` methods.
See [SDK-Type Bindings for Azure Functions](docs/sdk-type-bindings.md) for the
ownership model and extension implementation guidance.

## Related Projects

- **[Azure Functions Connector Extension](https://github.com/Azure/azure-functions-python-extensions/tree/main/azurefunctions-extensions-connectors)** — An Azure Functions trigger extension for receiving webhook callbacks from Connector Namespace managed connectors
- **[Connectors .NET SDK](https://github.com/Azure/Connectors-NET-SDK)** — .NET implementation of this SDK
- **[Connectors Node.js SDK](https://github.com/Azure/connectors-nodejs-sdk)** — Node.js implementation of this SDK

## Contributing

This project welcomes contributions and suggestions. Most contributions require you to agree to a Contributor License Agreement (CLA) declaring that you have the right to, and actually do, grant us the rights to use your contribution. For details, visit https://cla.opensource.microsoft.com.

When you submit a pull request, a CLA bot will automatically determine whether you need to provide a CLA and decorate the PR appropriately (e.g., status check, comment). Simply follow the instructions provided by the bot.

See [CONTRIBUTING.md](CONTRIBUTING.md) for detailed guidelines.

## Support

For issues and questions:

- 🐛 **Bug reports:** [File an issue](https://github.com/Azure/Connectors-Python-SDK/issues)
- 📚 **Documentation:** Browse the [source guides](docs/) and the [API reference](https://azure.github.io/connectors-python-sdk/).

See [SUPPORT.md](SUPPORT.md) for more information.

## License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## Code of Conduct

This project has adopted the [Microsoft Open Source Code of Conduct](https://opensource.microsoft.com/codeofconduct/).
For more information see the [Code of Conduct FAQ](https://opensource.microsoft.com/codeofconduct/faq/) or
contact [opencode@microsoft.com](mailto:opencode@microsoft.com) with any additional questions or comments.
