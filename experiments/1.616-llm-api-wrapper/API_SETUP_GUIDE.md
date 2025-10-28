# API Setup Guide: Getting Claude & OpenAI API Keys

**Experiment**: 1.616 - LLM API Wrapper
**Date**: 2025-10-27
**Estimated Time**: 15-20 minutes total
**Total Cost**: $5-10 initial credit (both providers offer free trial credits!)

---

## 🎯 What You'll Get

By the end of this guide, you'll have:
- ✅ Anthropic Claude API key (access to Claude 3.5 Sonnet, Claude 3 Opus)
- ✅ OpenAI API key (access to GPT-4, GPT-3.5)
- ✅ Both configured for the experiment
- ✅ Ready for Olympic judging scenarios (3+ LLM judges!)

---

## 💰 Cost Breakdown

### Free Credits (No Payment Required Initially)

**Anthropic Claude**:
- 🎁 **$5 free credit** on signup
- Lasts ~500-1000 API calls for testing
- No credit card required for free tier
- Enough for: This experiment + Olympic judging + prototyping

**OpenAI**:
- 🎁 **$5 free credit** on new accounts (sometimes $18 for students)
- Lasts ~1000 API calls for testing
- Credit card required but not charged until free credit exhausted
- Enough for: This experiment + significant prototyping

**Total Free Credits**: $5-$10 (plenty for this experiment!)

### Actual Cost for This Experiment

**Testing only** (20 API calls per method × 4 methods = 80 calls):
- Claude: ~$0.50-$1.00
- OpenAI: ~$0.30-$0.80
- **Total**: <$2 (well within free credits)

**With Olympic Judging** (3 models judging outputs):
- Claude: ~$2-3
- OpenAI: ~$1-2
- **Total**: ~$3-5 (still within free credits)

---

## 📋 Prerequisites

- [ ] Valid email address
- [ ] Phone number (for OpenAI verification)
- [ ] Credit card (for OpenAI, but won't be charged if using free credits)
- [ ] ~15-20 minutes

---

## Part 1: Anthropic Claude API Setup (5-7 minutes)

### Step 1: Create Anthropic Account

1. **Go to**: https://console.anthropic.com/
2. **Click**: "Sign Up" (top right)
3. **Choose**: Sign up with Google/Email
   - If email: Enter email + password
   - If Google: Use your Google account
4. **Verify email**: Check inbox, click verification link
5. **Complete profile**:
   - Name
   - Use case (select "Research" or "Development")
   - Optional: Company name

**Time**: 2-3 minutes

---

### Step 2: Get API Key

1. **After login**, you'll be at the Console Dashboard
2. **Click**: "API Keys" in left sidebar
   - Or go to: https://console.anthropic.com/settings/keys
3. **Click**: "Create Key" button
4. **Name your key**: `spawn-experiments-1616` (or similar)
5. **Copy the key**:
   ```
   sk-ant-api03-xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
   ```
   ⚠️ **Important**: Copy it NOW - you can't see it again!
6. **Save it temporarily**: Paste into a text file for now

**Time**: 1-2 minutes

---

### Step 3: Verify Free Credits

1. **Click**: "Billing" in left sidebar
   - Or go to: https://console.anthropic.com/settings/billing
2. **Check balance**: Should see "$5.00" or similar
3. **Set up payment** (optional for now):
   - Only needed when free credits exhausted
   - Can add credit card later

**Time**: 1 minute

---

### Step 4: Test the API Key

**Quick test** (in your terminal):
```bash
export ANTHROPIC_API_KEY="sk-ant-api03-xxxxx"

curl https://api.anthropic.com/v1/messages \
  -H "x-api-key: $ANTHROPIC_API_KEY" \
  -H "anthropic-version: 2023-06-01" \
  -H "content-type: application/json" \
  -d '{
    "model": "claude-3-5-sonnet-20241022",
    "max_tokens": 100,
    "messages": [{"role": "user", "content": "What is 2+2?"}]
  }'
```

**Expected response**:
```json
{
  "id": "msg_xxxxx",
  "type": "message",
  "role": "assistant",
  "content": [{"type": "text", "text": "2+2 equals 4."}],
  ...
}
```

**Time**: 1 minute

---

## Part 2: OpenAI API Setup (8-10 minutes)

### Step 1: Create OpenAI Account

1. **Go to**: https://platform.openai.com/signup
2. **Sign up**:
   - With Google/Microsoft account (faster)
   - OR with email + password
3. **Verify email**: Check inbox, click verification link
4. **Phone verification**:
   - Enter phone number
   - Receive SMS code
   - Enter code to verify

**Time**: 3-4 minutes

---

### Step 2: Add Payment Method (Required)

⚠️ **Note**: Credit card required to use API, but free credits applied first!

1. **After login**, go to: https://platform.openai.com/account/billing/overview
2. **Click**: "Add payment details"
3. **Enter credit card**:
   - Card number
   - Expiration date
   - CVV
   - Billing address
4. **Confirm**: Card saved but not charged yet

**Why required?**: Prevents abuse, but your free credits ($5-18) are used first

**Time**: 2-3 minutes

---

### Step 3: Check Free Credits

1. **Go to**: https://platform.openai.com/account/billing/overview
2. **Check**: "Free trial credits" section
   - Should see: "$5.00" or "$18.00" (student accounts)
   - Expiration date: Usually 3 months from signup
3. **Set spending limit** (recommended):
   - Click "Usage limits"
   - Set hard limit: $10 (or whatever you're comfortable with)
   - Set email alerts: At $1, $5, $9

**Time**: 1-2 minutes

---

### Step 4: Create API Key

1. **Go to**: https://platform.openai.com/api-keys
2. **Click**: "Create new secret key"
3. **Name your key**: `spawn-experiments-1616`
4. **Permissions** (optional): Leave default ("All")
5. **Copy the key**:
   ```
   sk-proj-xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
   ```
   ⚠️ **Important**: Copy it NOW - you can't see it again!
6. **Save it temporarily**: Paste into text file

**Time**: 1-2 minutes

---

### Step 5: Test the API Key

**Quick test** (in your terminal):
```bash
export OPENAI_API_KEY="sk-proj-xxxxx"

curl https://api.openai.com/v1/chat/completions \
  -H "Authorization: Bearer $OPENAI_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "model": "gpt-3.5-turbo",
    "messages": [{"role": "user", "content": "What is 2+2?"}],
    "max_tokens": 100
  }'
```

**Expected response**:
```json
{
  "id": "chatcmpl-xxxxx",
  "object": "chat.completion",
  "created": 1234567890,
  "model": "gpt-3.5-turbo",
  "choices": [
    {
      "message": {"role": "assistant", "content": "2+2 equals 4."},
      ...
    }
  ],
  ...
}
```

**Time**: 1 minute

---

## Part 3: Secure Storage of API Keys (3-5 minutes)

### Option A: Environment Variables (Recommended for Development)

**Create `.env` file** in experiment directory:
```bash
cd /home/ivanadamin/spawn-experiments/experiments/1.616-llm-api-wrapper
nano .env
```

**Add keys**:
```bash
# Anthropic Claude
ANTHROPIC_API_KEY=sk-ant-api03-xxxxxxxxxxxxxxxxxxxx

# OpenAI
OPENAI_API_KEY=sk-proj-xxxxxxxxxxxxxxxxxxxx

# Ollama (local, no key needed)
OLLAMA_BASE_URL=http://localhost:11434
```

**Save and secure**:
```bash
chmod 600 .env  # Only you can read
```

**Add to .gitignore** (prevent committing keys):
```bash
echo ".env" >> .gitignore
```

---

### Option B: System Environment Variables (Recommended for Production)

**Add to ~/.bashrc or ~/.zshrc**:
```bash
nano ~/.bashrc
```

**Add at the end**:
```bash
# API Keys for LLM Experiments
export ANTHROPIC_API_KEY="sk-ant-api03-xxxxxxxxxxxxxxxxxxxx"
export OPENAI_API_KEY="sk-proj-xxxxxxxxxxxxxxxxxxxx"
```

**Reload**:
```bash
source ~/.bashrc
```

**Verify**:
```bash
echo $ANTHROPIC_API_KEY  # Should print your key
echo $OPENAI_API_KEY     # Should print your key
```

---

### Option C: Config File (Good for Multiple Projects)

**Create config file**:
```bash
mkdir -p ~/.config/llm-experiments
nano ~/.config/llm-experiments/api_keys.json
```

**Add keys** (JSON format):
```json
{
  "anthropic": {
    "api_key": "sk-ant-api03-xxxxxxxxxxxxxxxxxxxx",
    "default_model": "claude-3-5-sonnet-20241022"
  },
  "openai": {
    "api_key": "sk-proj-xxxxxxxxxxxxxxxxxxxx",
    "default_model": "gpt-4"
  },
  "ollama": {
    "base_url": "http://localhost:11434",
    "default_model": "llama3.2"
  }
}
```

**Secure it**:
```bash
chmod 600 ~/.config/llm-experiments/api_keys.json
```

---

## Part 4: Verify Full Setup (2-3 minutes)

### Create Test Script

**Create `test_apis.py`**:
```python
#!/usr/bin/env python3
"""Test all three LLM provider APIs."""

import os
from anthropic import Anthropic
from openai import OpenAI
import ollama

def test_claude():
    """Test Anthropic Claude API."""
    print("Testing Claude API...")
    client = Anthropic(api_key=os.environ.get("ANTHROPIC_API_KEY"))

    message = client.messages.create(
        model="claude-3-5-sonnet-20241022",
        max_tokens=100,
        messages=[{"role": "user", "content": "What is 2+2?"}]
    )

    print(f"✅ Claude: {message.content[0].text}")
    return True

def test_openai():
    """Test OpenAI API."""
    print("\nTesting OpenAI API...")
    client = OpenAI(api_key=os.environ.get("OPENAI_API_KEY"))

    response = client.chat.completions.create(
        model="gpt-3.5-turbo",
        max_tokens=100,
        messages=[{"role": "user", "content": "What is 2+2?"}]
    )

    print(f"✅ OpenAI: {response.choices[0].message.content}")
    return True

def test_ollama():
    """Test Ollama (local)."""
    print("\nTesting Ollama API...")

    response = ollama.generate(
        model="llama3.2",
        prompt="What is 2+2? Answer in one sentence."
    )

    print(f"✅ Ollama: {response['response'][:100]}")
    return True

if __name__ == "__main__":
    print("=" * 60)
    print("LLM API Configuration Test")
    print("=" * 60)

    results = []

    try:
        results.append(("Claude", test_claude()))
    except Exception as e:
        print(f"❌ Claude failed: {e}")
        results.append(("Claude", False))

    try:
        results.append(("OpenAI", test_openai()))
    except Exception as e:
        print(f"❌ OpenAI failed: {e}")
        results.append(("OpenAI", False))

    try:
        results.append(("Ollama", test_ollama()))
    except Exception as e:
        print(f"❌ Ollama failed: {e}")
        results.append(("Ollama", False))

    print("\n" + "=" * 60)
    print("Summary:")
    for provider, success in results:
        status = "✅" if success else "❌"
        print(f"{status} {provider}")

    all_passed = all(success for _, success in results)
    if all_passed:
        print("\n🎉 All APIs working! Ready for experiment 1.616!")
    else:
        print("\n⚠️  Some APIs failed. Check error messages above.")
```

---

### Run Test

```bash
cd /home/ivanadamin/spawn-experiments/experiments/1.616-llm-api-wrapper

# Install required packages
pip install anthropic openai ollama

# Run test
python test_apis.py
```

**Expected output**:
```
============================================================
LLM API Configuration Test
============================================================
Testing Claude API...
✅ Claude: 2+2 equals 4.

Testing OpenAI API...
✅ OpenAI: 2 + 2 equals 4.

Testing Ollama API...
✅ Ollama: The answer is 4.

============================================================
Summary:
✅ Claude
✅ OpenAI
✅ Ollama

🎉 All APIs working! Ready for experiment 1.616!
```

---

## 🎓 Bonus: Olympic Judging Setup

Now that you have 3 LLM providers, you can use them for Olympic-style judging!

**Olympic Judging Pattern** (from 1.608):
```python
# Generate with one model
output = generate_with_method_1(prompt)

# Judge with 3 different models
claude_score = judge_with_claude(output)
openai_score = judge_with_openai(output)
ollama_score = judge_with_ollama(output)

# Average scores
final_score = (claude_score + openai_score + ollama_score) / 3
```

**Why this is powerful**:
- Reduces single-model bias
- More objective quality assessment
- Catches issues one model might miss
- Validated in 1.608 experiments

---

## 📊 Cost Monitoring

### Track Usage

**Anthropic Console**:
- Go to: https://console.anthropic.com/settings/billing
- View: Daily/monthly usage
- Set: Budget alerts

**OpenAI Dashboard**:
- Go to: https://platform.openai.com/usage
- View: Real-time usage by model
- Set: Hard spending limits

### Estimate Costs for This Experiment

**Per API call cost** (approximate):
- Claude 3.5 Sonnet: $0.003 per call (with 100 tokens)
- GPT-3.5-turbo: $0.001 per call (with 100 tokens)
- GPT-4: $0.03 per call (with 100 tokens)
- Ollama: FREE (local)

**Experiment 1.616 estimated**:
- Development/testing: 80 calls × $0.002 avg = **$0.16**
- Full evaluation: 80 calls × $0.002 avg = **$0.16**
- Olympic judging (if used): 240 calls × $0.002 avg = **$0.48**
- **Total**: ~$0.80 (well within free credits!)

---

## ⚠️ Security Best Practices

### DO:
- ✅ Store keys in environment variables or config files
- ✅ Add `.env` to `.gitignore`
- ✅ Use `chmod 600` on config files
- ✅ Rotate keys periodically
- ✅ Set spending limits
- ✅ Use separate keys for dev/prod

### DON'T:
- ❌ Commit keys to git repositories
- ❌ Share keys in Slack/Discord/etc.
- ❌ Hardcode keys in source code
- ❌ Use same key for multiple projects
- ❌ Leave keys in plain text files

### If Key Compromised:
1. **Immediately revoke** key in provider console
2. **Check billing** for unauthorized usage
3. **Create new key**
4. **Update environment variables**

---

## 🔧 Troubleshooting

### "Invalid API Key" Error

**Claude**:
- Check key starts with `sk-ant-api03-`
- Verify key copied completely (they're long!)
- Check environment variable: `echo $ANTHROPIC_API_KEY`

**OpenAI**:
- Check key starts with `sk-proj-` or `sk-`
- Verify key not expired
- Check billing: Free credits might be exhausted

---

### "Rate Limit Exceeded" Error

- Wait 60 seconds and retry
- For experiment: Shouldn't hit this (low volume)
- If persistent: Check if multiple processes using same key

---

### "Insufficient Credits" Error

**Check balance**:
- Anthropic: https://console.anthropic.com/settings/billing
- OpenAI: https://platform.openai.com/usage

**Solutions**:
- Add payment method
- Request credit extension (sometimes available for students/researchers)
- Use Ollama only (free)

---

## ✅ Checklist: You're Ready When...

- [x] Anthropic account created
- [x] Claude API key obtained
- [x] OpenAI account created
- [x] OpenAI API key obtained
- [x] Keys stored securely (`.env` or `~/.bashrc`)
- [x] `.gitignore` updated
- [x] All 3 APIs tested (test script passes)
- [x] Free credits verified
- [x] Spending limits set (optional but recommended)

**When all checked**: 🎉 **Ready to start Experiment 1.616!**

---

## 📚 Additional Resources

**Anthropic Claude**:
- Documentation: https://docs.anthropic.com/
- API Reference: https://docs.anthropic.com/claude/reference/
- Pricing: https://www.anthropic.com/pricing
- SDK (Python): https://github.com/anthropics/anthropic-sdk-python

**OpenAI**:
- Documentation: https://platform.openai.com/docs/
- API Reference: https://platform.openai.com/docs/api-reference
- Pricing: https://openai.com/pricing
- SDK (Python): https://github.com/openai/openai-python

**Ollama**:
- Documentation: https://ollama.com/
- Library: https://github.com/ollama/ollama-python
- Models: https://ollama.com/library

---

## 🚀 Next Steps

1. ✅ Complete this setup guide
2. ✅ Run test script to verify all APIs working
3. ➡️ Proceed to **TASK_SPECIFICATION.md** (API wrapper design)
4. ➡️ Write **PREDICTIONS.md** (hypothesis and predictions)
5. ➡️ Execute experiment (parallel 4-method execution)

---

**Setup Status**: Ready for experiment execution!
**Total Setup Time**: ~15-20 minutes
**Total Cost**: $0 (using free credits)
**Next Document**: TASK_SPECIFICATION.md
