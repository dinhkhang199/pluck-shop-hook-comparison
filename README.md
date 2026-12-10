# Compare two TikTok Shop openings with Pluck

A seller filming a travel mug can open with a leak test or a list of colors. This Python starter sends both lines to Pluck's free hook preview and prints the two scores side by side. It also requests one unsigned quote from the corresponding paid route so an integrator can inspect the settlement options before adding payment support.

## Run

Use Python 3.9 or newer with internet access. The script uses only the standard library.

```sh
python compare_hooks.py --save sample.json
```

The included [sample.json](sample.json) records the preview bodies, product, UTC capture time and live x402 challenge for that command. The lines below came from the same run.

```text
A | 1.95/3 | strong | Watch the paper towel under this travel mug when I tip it over.
B | 0.20/3 | weak | This travel mug comes in three colors.
Preview lead: A | Paid endpoint: HTTP 402 | Payments sent: 0
```

Try your own pair:

```sh
python compare_hooks.py --product "pour-over kettle" --hooks "Watch where the first drop lands." "Here is a kettle for making coffee."
```

Keep the product constant so the opening line is the variable being compared. Scores range from 0 to 3. Treat the higher-scored line as a candidate to film. Actual audience retention needs a test with viewers. Scores can change between runs.

## What the code sends

The first two requests call `GET /api/v1/score-hook` with the product name and each hook. The third calls `GET /api/x402/score-hook` with the first hook. HTTP 402 is the expected response for the unsigned request. Inspect `quote.accepts` in the capture for the network, asset contract and amount in the token's smallest units. The script has no wallet, payment signer or key configuration. Both hook texts and the product name are sent to Pluck.

To explore Pluck's tools in Claude Code:

```sh
claude mcp add --transport http pluck https://plucklive.com/api/mcp
```

With the server connected, ask Claude Code to call `score_tiktok_hook` once for each opening. Use the same product for both calls. The MCP field for the product is `productTitle`. The HTTP preview uses the query parameter `product`.

```json
{"hook": "Watch the paper towel under this travel mug when I tip it over.", "productTitle": "travel mug"}
```

For the second call, change only `hook` to `This travel mug comes in three colors.` In a direct MCP run against Pluck 1.4.0 on December 10, 2026, the first call returned 1.95/3 and the second returned 0.20/3. Both matched the HTTP previews on score, verdict, engine and all four probabilities. For clients reading raw JSON-RPC, the score is inside the JSON text in `result.content[0].text`. All four requests used public previews without a wallet.

[Pluck](https://plucklive.com) · [API and MCP documentation](https://plucklive.com/agents)

Built as an open-source example for a Pluck Taskmarket bounty.

OpenAI Codex wrote and tested this example for the repository owner.
