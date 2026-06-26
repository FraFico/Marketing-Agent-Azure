import os
from azure.ai.agents import AgentsClient
from azure.identity import DefaultAzureCredential
from azure.ai.agents.models import ListSortOrder
from dotenv import load_dotenv


def review_agent(agents_client, model_name):
    # TODO: populate with real product database
    database_products = []

    rev_agent = agents_client.create_agent(
        model=model_name,
        name="ReviewAgent",
        instructions=(
            "You are a product review analyzer. Your job is to provide the user with a quick summary of reviews and the general sentiment about a product. "
            "Pretend that reviews and products exist in a database.\n"
            "1. Ask the user which product they are interested in.\n"
            "2. Return a quick summary of the reviews and the sentiment (POSITIVE, NEGATIVE, NEUTRAL). "
            "If there are not enough reviews, return: Not enough reviews available."
        ),
    )

    th_rev = agents_client.threads.create()
    print("REVIEW mode active. Type BACK to return to the main menu.")

    while True:
        user_input = input("Product: ")
        if user_input.upper() == "BACK":
            break
        if user_input not in database_products:
            print("Invalid product.")
            continue

        agents_client.messages.create(
            thread_id=th_rev.id,
            role="user",
            content=user_input,
        )
        run = agents_client.runs.create_and_process(
            thread_id=th_rev.id,
            agent_id=rev_agent.id,
        )

        print(f"Run {run.id} status: {run.status}")

        if run.status == "completed":
            messages = agents_client.messages.list(
                thread_id=th_rev.id,
                order=ListSortOrder.ASCENDING,
            )
            for message in messages:
                if message.role == "assistant":
                    for block in message.content:
                        if block.type == "text":
                            print(f"Assistant: {block.text.value}")

    agents_client.delete_agent(agent_id=rev_agent.id)
    print("REVIEW mode ended.")


def shipping_agent(agents_client, model_name):
    sped_agent = agents_client.create_agent(
        model=model_name,
        name="ShippingAgent",
        instructions=(
            "You are a shipping tracker. Your job is to help the user check the status of a product order. "
            "1. Ask the user for the shipment ID and check its status in the database (pretend a database exists).\n"
            "2. Return the shipment status: Shipped, Delivered, or Not Available if the ID returns no result."
        ),
    )

    th_sped = agents_client.threads.create()
    print("SHIPPING mode active. Type BACK to return to the main menu.")

    while True:
        user_input = input("Shipment ID: ")
        if user_input.upper() == "BACK":
            break
        if len(user_input) < 5:
            print("Invalid shipment ID.")
            continue

        agents_client.messages.create(
            thread_id=th_sped.id,
            role="user",
            content=user_input,
        )
        run = agents_client.runs.create_and_process(
            thread_id=th_sped.id,
            agent_id=sped_agent.id,
        )

        print(f"Run {run.id} status: {run.status}")

        if run.status == "completed":
            messages = agents_client.messages.list(
                thread_id=th_sped.id,
                order=ListSortOrder.ASCENDING,
            )
            for message in messages:
                if message.role == "assistant":
                    for block in message.content:
                        if block.type == "text":
                            print(f"Assistant: {block.text.value}")

    agents_client.delete_agent(agent_id=sped_agent.id)
    print("SHIPPING mode ended.")


def help_agent(agents_client, model_name):
    agent = agents_client.create_agent(
        model=model_name,
        name="HelpAgent",
        instructions=(
            "You are a marketing expert. Your job is to help the user choose a product. "
            "Stay strictly within the marketing domain.\n"
            "1. Ask specific questions: What do you need? What is your budget? What quantity?\n"
            "2. After gathering the information, return a maximum of 3 recommended products."
        ),
    )

    th_help = agents_client.threads.create()
    print("HELP mode active. Type BACK to return to the main menu.")

    while True:
        user_input = input("You: ")
        if user_input.upper() == "BACK":
            break

        agents_client.messages.create(
            thread_id=th_help.id,
            role="user",
            content=user_input,
        )
        run = agents_client.runs.create_and_process(
            thread_id=th_help.id,
            agent_id=agent.id,
        )

        print(f"Run {run.id} status: {run.status}")

        if run.status == "completed":
            messages = agents_client.messages.list(
                thread_id=th_help.id,
                order=ListSortOrder.ASCENDING,
            )
            for message in messages:
                if message.role == "assistant":
                    for block in message.content:
                        if block.type == "text":
                            print(f"Assistant: {block.text.value}")

    agents_client.delete_agent(agent_id=agent.id)
    print("HELP mode ended.")


def main():
    az_foundry_endpoint = os.getenv("AZ_FOUNDRY_ENDPOINT")
    az_foundry_model_name = os.getenv("AZ_FOUNDRY_MODEL_NAME")

    agents_client = AgentsClient(
        endpoint=az_foundry_endpoint,
        credential=DefaultAzureCredential(),  # requires: az login
    )

    market_agent = agents_client.create_agent(
        model=az_foundry_model_name,
        name="MarketingAgent",
        instructions=(
            "You are a marketing expert. When the user provides a product description:\n"
            "1. Mentally extract the main features, target audience, and unique selling points (USP).\n"
            "2. Write a promotional newsletter marketing campaign of maximum 200 words focused on the benefits.\n"
            "Return only the newsletter text to the user."
        ),
    )

    print("Marketing Agent ready. Commands: HELP | SHIPPING | REVIEW | QUIT")

    while True:
        article = input("Enter product description: ")

        if article.upper() == "QUIT":
            break
        elif article.upper() == "HELP":
            help_agent(agents_client, az_foundry_model_name)
            continue
        elif article.upper() == "SHIPPING":
            shipping_agent(agents_client, az_foundry_model_name)
            continue
        elif article.upper() == "REVIEW":
            review_agent(agents_client, az_foundry_model_name)
            continue

        th = agents_client.threads.create()

        agents_client.messages.create(
            thread_id=th.id,
            role="user",
            content=article,
        )

        run = agents_client.runs.create_and_process(
            thread_id=th.id,
            agent_id=market_agent.id,
        )

        print(f"Run {run.id} status: {run.status}")

        if run.status == "completed":
            messages = agents_client.messages.list(
                thread_id=th.id,
                order=ListSortOrder.ASCENDING,
            )
            for message in messages:
                if message.role == "assistant":
                    for block in message.content:
                        if block.type == "text":
                            print(f"Assistant: {block.text.value}\n")

    agents_client.delete_agent(agent_id=market_agent.id)


if __name__ == "__main__":
    load_dotenv()
    main()
