# Marketing Agent

A CLI-based multi-agent application built with Azure AI Foundry. The main agent generates promotional newsletter content from product descriptions. Sub-agents handle help, shipping tracking, and product reviews.

## Agents

| Command | Agent | Description |
|---|---|---|
| *(default)* | MarketingAgent | Generates a promotional newsletter (max 200 words) from a product description |
| `HELP` | HelpAgent | Helps the user choose a product based on needs and budget |
| `SHIPPING` | ShippingAgent | Checks the status of a shipment by ID |
| `REVIEW` | ReviewAgent | Summarizes product reviews and returns overall sentiment |
| `QUIT` | — | Exits the application |

## Requirements

- Python 3.8+
- Azure subscription with an AI Foundry resource
- Azure CLI (`az login`) for authentication

## Setup

1. Clone the repository:
   ```bash
   git clone https://github.com/your-username/marketing-agent.git
   cd marketing-agent
   ```

2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

3. Copy the example environment file and fill in your values:
   ```bash
   cp .env.example .env
   ```

4. Authenticate with Azure:
   ```bash
   az login
   ```

5. Run the application:
   ```bash
   python main.py
   ```

## Environment Variables

| Variable | Description |
|---|---|
| `AZ_FOUNDRY_ENDPOINT` | Your Azure AI Foundry endpoint URL |
| `AZ_FOUNDRY_MODEL_NAME` | Model deployment name (e.g. `gpt-4o-mini`) |
