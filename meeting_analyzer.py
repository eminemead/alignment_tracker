import dspy
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Configure DSPy (prefer Anthropic if available, fallback to OpenAI)
anthropic_key = os.getenv('ANTHROPIC_API_KEY')
openai_key = os.getenv('OPENAI_API_KEY')

if anthropic_key:
    lm = dspy.Anthropic(model='claude-3-5-sonnet-20241022', api_key=anthropic_key)
elif openai_key:
    lm = dspy.OpenAI(model='gpt-4', api_key=openai_key)
else:
    raise ValueError("Either ANTHROPIC_API_KEY or OPENAI_API_KEY must be set")

dspy.settings.configure(lm=lm)

class MeetingClassifier(dspy.Module):
    """Classify meeting type"""

    def __init__(self):
        super().__init__()
        self.classify = dspy.ChainOfThought("meeting_text -> meeting_type")

    def forward(self, meeting_text):
        prediction = self.classify(meeting_text=meeting_text[:2000])  # Truncate for token limit
        return prediction.meeting_type

class MeetingRater(dspy.Module):
    """Rate meeting quality on multiple dimensions"""

    def __init__(self):
        super().__init__()
        self.rate = dspy.ChainOfThought("meeting_text -> engagement_score, clarity_score, action_items_score, overall_rating")

    def forward(self, meeting_text):
        prediction = self.rate(meeting_text=meeting_text[:2000])
        return {
            'engagement': prediction.engagement_score,
            'clarity': prediction.clarity_score,
            'action_items': prediction.action_items_score,
            'overall': prediction.overall_rating
        }

class MeetingSummarizer(dspy.Module):
    """Extract key insights and summary"""

    def __init__(self):
        super().__init__()
        self.summarize = dspy.ChainOfThought("meeting_text -> key_insights, brief_summary")

    def forward(self, meeting_text):
        prediction = self.summarize(meeting_text=meeting_text[:2000])
        return {
            'key_insights': prediction.key_insights,
            'summary': prediction.brief_summary
        }

def analyze_meeting(meeting_text):
    """Complete analysis pipeline"""
    classifier = MeetingClassifier()
    rater = MeetingRater()
    summarizer = MeetingSummarizer()

    meeting_type = classifier(meeting_text)
    ratings = rater(meeting_text)
    insights = summarizer(meeting_text)

    return {
        'type': meeting_type,
        'ratings': ratings,
        'insights': insights
    }

# Example usage
if __name__ == "__main__":
    sample_text = "会议开始，大家讨论产品功能。产品经理提出了新需求，开发团队反馈技术可行性..."
    result = analyze_meeting(sample_text)
    print(result)
