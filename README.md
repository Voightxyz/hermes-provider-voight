# Voight provider for Hermes Agent

Use the models on [Voight](https://voight.xyz) in
[Hermes Agent](https://github.com/NousResearch/hermes-agent): Qwen, GLM, Gemini, Mistral and Muse with
one API key and one balance.

## Install

    hermes plugins install voight

The plugin is in the [Hermes Marketplace](https://hermesagent.com/marketplace/voight). To install the
latest code from this repository instead:

    hermes plugins install Voightxyz/hermes-provider-voight

## Set up

1. Create a key at https://dashboard.voight.xyz/keys
2. `export VOIGHT_API_KEY=vk_...`
3. Run `hermes model` and pick Voight, or start with a model directly:

       hermes chat --provider voight -m qwen/qwen3.8-27b

## Models

The picker reads the live list from `GET https://gateway.voight.xyz/v1/models`, so new models appear
without updating the plugin. Hermes needs a context window of at least 64K tokens, so smaller models
are left out. Prices and context windows: https://voight.xyz/models

Voight's API takes text only for now.

## What this plugin does

- Registers one model provider profile. No tools, hooks, middleware, commands or background
  processes.
- Hermes sends your prompts, conversation history, tool definitions and tool results to
  https://gateway.voight.xyz/v1 (or `VOIGHT_BASE_URL`) with your `VOIGHT_API_KEY`. Voight passes each
  request to the provider that serves the model you chose.
- Voight keeps the numbers of each call (model, tokens, cost, timing). It does not store the content
  of prompts or answers.
- The plugin itself makes one kind of network call: it reads the public model list, without sending
  your key.
- Usage is billed per token from your Voight balance.
- No telemetry, no self-updates, no dependencies beyond Hermes.

To use a [gateway you host yourself](https://docs.voight.xyz/gateway/self-hosting), set
`VOIGHT_BASE_URL`.

## License

Apache 2.0
