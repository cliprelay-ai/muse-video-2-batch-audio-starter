# Meta Muse Video 2.0 (`muse-video-2`) Batch Audio-Video API Starter

Generate 720p native-audio AI videos in batches (4–30 seconds continuous duration, 8 aspect ratios, up to 10 reference images) at **$0.018/second** via [ClipRelay AI](https://cliprelayai.com/models/muse-video-2) (28% below the $0.025/s reference rate, 0% top-up fee, 100% auto-refund on failure).

- **Live model page & pricing:** https://cliprelayai.com/models/muse-video-2
- **Full pricing & batch cost guide:** https://cliprelayai.com/blog/meta-muse-video-2-api-pricing-batch-audio-video-guide
- **Remote MCP server:** `https://cliprelayai.com/mcp`

## Why `muse-video-2` for batch pipelines?

| Spec | Value |
| --- | --- |
| Model ID | `muse-video-2` (Meta) |
| Rate (720p + native audio) | **$0.018 / second** (~555 seconds per $10) |
| Duration range | **4–30 seconds** continuous |
| Aspect ratios | `16:9`, `9:16`, `1:1`, `4:3`, `3:4`, `3:2`, `2:3`, `21:9` |
| Reference inputs | Text-to-video, first-frame I2V, up to **10 reference images** |
| Failure billing | **100% automatic refund** on failed or moderated tasks |

## Quickstart (Python batch CSV runner)

```bash
pip install requests
export CLIPRELAY_API_KEY="sk-your-key"
python batch_generate.py --csv shots.csv --dry-run
python batch_generate.py --csv shots.csv --out ./outputs
```

## Remote MCP (Cursor / Claude Code / Windsurf)

Copy `mcp-config.json` into your MCP client settings and replace `YOUR_CLIPRELAY_API_KEY`:

```json
{
  "mcpServers": {
    "cliprelay-ai": {
      "url": "https://cliprelayai.com/mcp",
      "headers": {
        "Authorization": "Bearer YOUR_CLIPRELAY_API_KEY"
      }
    }
  }
}
```

## License

MIT — see [LICENSE](./LICENSE).
