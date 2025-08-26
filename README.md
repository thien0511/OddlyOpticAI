## OddlyOpticAI
Lightweight scripts for:
- Fetching tweets via TwitterAPI.io
- Manually customizing prompts
- Generating viral Ads via Vertex AI (Veo 3 preview)

### Environment variables (.env)

# TwitterAPI.io
TWITTERAPI_API_KEY=your_twitterapi_io_key

# Google Cloud (Vertex AI via google-genai)
GOOGLE_GENAI_USE_VERTEXAI=true
GOOGLE_CLOUD_PROJECT=your_gcp_project_id
GOOGLE_CLOUD_LOCATION=us-central1

- Create a secret named `gcp-credentials` containing the Service Account JSON.

### Install dependencies
There is no requirements file yet; install the needed packages directly:

```bash
pip install python-dotenv requests elevenlabs
pip install google-genai google-cloud-secret-manager google-auth
```

### Scripts and how to run
Step 1 fetch_prompts_from_twitter.py
  - Searches Twitter for prompt-like tweets (Veo3-related) and writes a CSV (`veo3_prompt_tweets.csv`).
  - Requires `TWITTERAPI_API_KEY`.
  - Run:
    ```bash
    python fetch_prompts_from_twitter.py
    ```
  - output: veo3_prompt_tweets.csv

Step 2 customize prompt csv file manually
  - manually add column "prompts"
  - get the prompts from column "text" and clean to get prompts
  - output: file veo3_prompt_tweets.csv with column "prompts" ready for generate Ads

- generate_ads_using_gemini.py
  - Example of generating an 8s video (Veo 3 preview) using the google-genai SDK on Vertex AI.
  - Same GCP/Secret Manager setup as above. Writes an MP4 to disk.
  - Run:
    ```bash
    python generate_ads_using_gemini.py
    ```
### Current version
- I have generated Ads for the first 5 prompts
- Ads were generated using manual prompts

### Next upgrade
- create pipeline to get prompts from column "prompts" in csv file that is created in step 2.
- generate automatically

