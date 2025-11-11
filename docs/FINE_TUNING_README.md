# Fine-Tuning Dataset for Late-In Exception Management Chatbot

This directory contains the fine-tuning datasets and API function definitions for training an AI assistant to handle late-in exception management tasks.

## Files Overview

### 1. `api_functions.py`
Contains all function definitions that will be used as tools/function calls in the fine-tuned model.

**Functions included:**
- `get_late_in_records` - Retrieve late-in exception records
- `get_record_summary` - Get summary of late-in records
- `submit_excuse_decision` - Submit excuse decisions (Yes/No)
- `filter_records_by_station` - Filter by station(s)
- `filter_records_by_employee` - Filter by employee ID or name
- `filter_records_by_date` - Filter by date range
- `get_employee_late_history` - Get historical late-in records for an employee
- `bulk_excuse_records` - Apply same decision to multiple records
- `skip_record` - Skip a record
- `get_station_statistics` - Get station-specific statistics
- `remind_later` - Set reminder for later review
- `export_records` - Export records to CSV/Excel/PDF
- `attach_evidence` - Attach evidence to a record
- `update_record_status` - Update record status
- `search_records` - Search records by query

**Usage:**
```python
from api_functions import get_tools_for_openai, FUNCTION_DEFINITIONS

# Get tools array for OpenAI API
tools = get_tools_for_openai()

# Use in chat completion
response = openai.ChatCompletion.create(
    model="gpt-4",
    messages=[...],
    tools=tools,
    tool_choice="auto"
)
```

### 2. `training_data.jsonl`
Large training dataset with **86 examples** covering diverse utterances and function mappings.

**Format:** Each line is a JSON object with:
```json
{
  "messages": [
    {"role": "system", "content": "System prompt"},
    {"role": "user", "content": "User utterance"},
    {"role": "assistant", "content": null, "function_call": {"name": "function_name", "arguments": "{...}"}}
  ]
}
```

**Coverage:**
- 20+ variations for retrieving late-in records
- 10+ variations for getting summaries
- 10+ variations for submitting excuse decisions
- 8+ variations for filtering by station
- 10+ variations for filtering by employee
- 8+ variations for date filtering
- 20+ variations for other functions (bulk actions, skip, export, etc.)

### 3. `testing_data.jsonl`
Testing dataset with **20 examples** for evaluating model performance.

Contains different phrasings and edge cases not seen in training:
- Casual language ("Pull up", "Give me", "Show me")
- Abbreviated requests ("Stats for LAX", "Mark 12121 resolved")
- Implicit context ("Approve this one", "Pass on this one")

### 4. `validation_data.jsonl`
Validation dataset with **20 examples** for monitoring training progress.

Includes:
- Alternative phrasings
- Multi-station filters
- Different time ranges
- Various excuse reasons
- Edge cases

## Dataset Statistics

| Dataset | Examples | Purpose |
|---------|----------|---------|
| Training | 86 | Primary training data |
| Testing | 20 | Performance evaluation |
| Validation | 20 | Training progress monitoring |
| **Total** | **126** | **Complete dataset** |

## Function Call Distribution

The training data covers all 15 API functions with appropriate distribution:

1. **get_late_in_records** - 20 examples (23%)
2. **get_record_summary** - 10 examples (12%)
3. **submit_excuse_decision** - 10 examples (12%)
4. **filter_records_by_station** - 8 examples (9%)
5. **filter_records_by_employee** - 10 examples (12%)
6. **filter_records_by_date** - 8 examples (9%)
7. **bulk_excuse_records** - 3 examples (3%)
8. **get_employee_late_history** - 2 examples (2%)
9. **skip_record** - 3 examples (3%)
10. **remind_later** - 3 examples (3%)
11. **export_records** - 3 examples (3%)
12. **update_record_status** - 3 examples (3%)
13. **attach_evidence** - 3 examples (3%)
14. **search_records** - 2 examples (2%)
15. **get_station_statistics** - 2 examples (2%)

## Fine-Tuning with OpenAI

### Step 1: Prepare the Data

The JSONL files are already formatted correctly for OpenAI fine-tuning.

### Step 2: Upload Training File

```python
import openai

# Upload training file
with open("training_data.jsonl", "rb") as f:
    training_file = openai.File.create(
        file=f,
        purpose="fine-tune"
    )

print(f"Training file ID: {training_file.id}")
```

### Step 3: Upload Validation File (Optional)

```python
# Upload validation file
with open("validation_data.jsonl", "rb") as f:
    validation_file = openai.File.create(
        file=f,
        purpose="fine-tune"
    )

print(f"Validation file ID: {validation_file.id}")
```

### Step 4: Create Fine-Tuning Job

```python
# Create fine-tuning job
fine_tune = openai.FineTuningJob.create(
    training_file=training_file.id,
    validation_file=validation_file.id,  # Optional
    model="gpt-3.5-turbo-0125",  # or "gpt-4-0613"
    hyperparameters={
        "n_epochs": 3,  # Adjust based on your needs
    }
)

print(f"Fine-tuning job ID: {fine_tune.id}")
```

### Step 5: Monitor Training

```python
# Check status
status = openai.FineTuningJob.retrieve(fine_tune.id)
print(f"Status: {status.status}")

# List events
events = openai.FineTuningJob.list_events(id=fine_tune.id, limit=10)
for event in events.data:
    print(event.message)
```

### Step 6: Use Fine-Tuned Model

```python
from api_functions import get_tools_for_openai

# Once training is complete, use the fine-tuned model
response = openai.ChatCompletion.create(
    model="ft:gpt-3.5-turbo-0125:your-org:model-name:job-id",
    messages=[
        {"role": "system", "content": "You are a helpful assistant for managing late-in exceptions."},
        {"role": "user", "content": "Show me late arrivals at Houston"}
    ],
    tools=get_tools_for_openai(),
    tool_choice="auto"
)

# Handle function call
if response.choices[0].message.tool_calls:
    tool_call = response.choices[0].message.tool_calls[0]
    function_name = tool_call.function.name
    function_args = json.loads(tool_call.function.arguments)
    print(f"Function: {function_name}")
    print(f"Arguments: {function_args}")
```

## Testing the Fine-Tuned Model

Use the testing dataset to evaluate model performance:

```python
import json

# Load testing data
with open("testing_data.jsonl", "r") as f:
    test_cases = [json.loads(line) for line in f]

correct = 0
total = len(test_cases)

for test_case in test_cases:
    messages = test_case["messages"]
    expected_function = messages[2]["function_call"]["name"]
    
    # Get model prediction
    response = openai.ChatCompletion.create(
        model="ft:gpt-3.5-turbo:your-model",
        messages=messages[:2],  # System + User
        tools=get_tools_for_openai(),
        tool_choice="auto"
    )
    
    if response.choices[0].message.tool_calls:
        predicted_function = response.choices[0].message.tool_calls[0].function.name
        if predicted_function == expected_function:
            correct += 1

accuracy = (correct / total) * 100
print(f"Accuracy: {accuracy:.2f}%")
```

## Utterance Variations Covered

The dataset includes various ways users might phrase requests:

### Formal
- "Show me all late-in records for today"
- "I need to see late arrivals at Las Vegas station"
- "Get me a summary of all late-in records"

### Casual
- "Pull up Atlanta station late-ins"
- "Give me the overview"
- "Stats for LAX please"

### Abbreviated
- "Show me LAS and MIA"
- "Mark 12121 resolved"
- "Pass on this one"

### Implicit Context
- "Approve this one - had a flat tire"
- "Not excused - third time this week"
- "Move to next"

## Best Practices

1. **Start with base model testing** - Test with GPT-3.5-turbo or GPT-4 before fine-tuning
2. **Monitor validation metrics** - Use validation data to prevent overfitting
3. **Adjust epochs** - Start with 3 epochs, increase if underfitting
4. **Expand dataset** - Add more examples for underperforming functions
5. **Regular evaluation** - Test with real user queries periodically

## Extending the Dataset

To add more training examples:

```python
import json

new_example = {
    "messages": [
        {"role": "system", "content": "You are a helpful assistant for managing late-in exceptions."},
        {"role": "user", "content": "Your new utterance here"},
        {"role": "assistant", "content": None, "function_call": {
            "name": "function_name",
            "arguments": '{"param": "value"}'
        }}
    ]
}

# Append to training file
with open("training_data.jsonl", "a") as f:
    f.write(json.dumps(new_example) + "\n")
```

## Integration with Existing Chatbot

The fine-tuned model can be integrated with the existing `chat.js` and `chatbot.html`:

1. Replace static flow logic with LLM-based intent detection
2. Use function calls to trigger appropriate UI actions
3. Maintain conversation context across turns
4. Handle multi-turn conversations naturally

## Cost Estimation

**Training Cost (GPT-3.5-turbo):**
- Training tokens: ~86 examples × ~150 tokens = ~12,900 tokens
- Cost: ~$0.10 per training run

**Inference Cost:**
- Per request: ~$0.0015 - $0.002 (depending on response length)

## Support

For questions or issues:
1. Review the function definitions in `api_functions.py`
2. Check example utterances in the JSONL files
3. Refer to OpenAI's fine-tuning documentation
4. Test with the provided testing dataset

## Version History

- **v1.0** (2024-11-10): Initial dataset with 126 examples covering 15 API functions
