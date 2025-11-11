# Fine-Tuning Quick Reference Card

## 📦 Files Overview

| File | Purpose | Size |
|------|---------|------|
| `api_functions.py` | 15 function definitions | 11 KB |
| `training_data.jsonl` | 86 training examples | 34 KB |
| `testing_data.jsonl` | 20 test examples | 8 KB |
| `validation_data.jsonl` | 20 validation examples | 8 KB |
| `validate_datasets.py` | Dataset validation script | 7 KB |
| `fine_tune_model.py` | Fine-tuning automation | 9 KB |
| `FINE_TUNING_README.md` | Full documentation | 9 KB |
| `FINE_TUNING_SUMMARY.md` | Implementation summary | 8 KB |

## 🚀 Quick Commands

### Validate Datasets
```bash
python3 validate_datasets.py
```

### Full Fine-Tuning Workflow
```bash
export OPENAI_API_KEY='your-key'
python3 fine_tune_model.py --full
```

### Step-by-Step
```bash
# 1. Upload
python3 fine_tune_model.py --upload

# 2. Create job
python3 fine_tune_model.py --create

# 3. Monitor
python3 fine_tune_model.py --monitor <job-id>

# 4. Test
python3 fine_tune_model.py --test <model-name>

# 5. List jobs
python3 fine_tune_model.py --list
```

## 📊 Dataset Stats

- **Total Examples**: 126
- **Training**: 86 (68%)
- **Testing**: 20 (16%)
- **Validation**: 20 (16%)
- **Functions**: 15 (100% coverage)

## 🎯 Top 5 Functions

1. `get_late_in_records` - 20 examples (23%)
2. `get_record_summary` - 10 examples (12%)
3. `submit_excuse_decision` - 10 examples (12%)
4. `filter_records_by_employee` - 10 examples (12%)
5. `filter_records_by_station` - 8 examples (9%)

## 💡 Example Utterances

### Get Records
- "Show me all late-in records for today"
- "Display late arrivals at Houston"
- "What are the pending exceptions?"

### Submit Decision
- "Approve record 12345 - medical emergency"
- "Deny this record - repeated offense"
- "Excuse approved - traffic delay"

### Filter
- "Show me LAS and MIA stations"
- "Find records for John Doe"
- "Records from Nov 1 to Nov 10"

## 🔧 Function Categories

### Retrieval (5 functions)
- `get_late_in_records`
- `get_record_summary`
- `get_employee_late_history`
- `get_station_statistics`
- `search_records`

### Filtering (3 functions)
- `filter_records_by_station`
- `filter_records_by_employee`
- `filter_records_by_date`

### Actions (4 functions)
- `submit_excuse_decision`
- `bulk_excuse_records`
- `update_record_status`
- `attach_evidence`

### Utilities (3 functions)
- `skip_record`
- `remind_later`
- `export_records`

## 💰 Cost Estimates

### GPT-3.5-Turbo
- Training: ~$0.10/run
- Inference: ~$0.002/request
- Monthly (30k): ~$60

### GPT-4
- Training: ~$0.80/run
- Inference: ~$0.06/request
- Monthly (30k): ~$1,800

## ✅ Validation Checklist

- [x] All 15 functions defined
- [x] 100% function coverage
- [x] Valid JSON format
- [x] Proper message structure
- [x] Diverse utterances
- [x] Testing dataset ready
- [x] Validation dataset ready
- [x] Documentation complete

## 🎓 Best Practices

1. ✓ Start with GPT-3.5-turbo
2. ✓ Use 3-5 epochs
3. ✓ Monitor validation loss
4. ✓ Test before production
5. ✓ Version your models

## 📞 Integration Example

```python
from openai import OpenAI
from api_functions import get_tools_for_openai

client = OpenAI()

response = client.chat.completions.create(
    model="ft:gpt-3.5-turbo:org:name:id",
    messages=[
        {"role": "system", "content": "You are a helpful assistant."},
        {"role": "user", "content": "Show me Houston late-ins"}
    ],
    tools=get_tools_for_openai()
)

# Handle function call
tool_call = response.choices[0].message.tool_calls[0]
print(f"Function: {tool_call.function.name}")
print(f"Args: {tool_call.function.arguments}")
```

## 🐛 Troubleshooting

| Issue | Solution |
|-------|----------|
| Low accuracy | Add more examples |
| Overfitting | Reduce epochs |
| Wrong function | Improve descriptions |
| API error | Check API key |
| Upload fails | Check file format |

## 📚 Documentation

- `FINE_TUNING_README.md` - Complete guide
- `FINE_TUNING_SUMMARY.md` - Implementation details
- `api_functions.py` - Function definitions
- This file - Quick reference

## 🎉 Status

✅ **Ready for Fine-Tuning**

All datasets validated and ready to use!

---

**Last Updated**: November 10, 2024  
**Version**: 1.0
