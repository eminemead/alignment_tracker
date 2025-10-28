import dspy
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Configure DSPy (prefer Anthropic, then OpenRouter, fallback to OpenAI)
# anthropic_key = os.getenv('ANTHROPIC_API_KEY')
openrouter_key = os.getenv('OPENROUTER_API_KEY')
# openai_key = os.getenv('OPENAI_API_KEY')

if anthropic_key:
    lm = dspy.Anthropic(model='claude-3-5-sonnet-20241022', api_key=anthropic_key)
elif openrouter_key:
    # Use OpenRouter with OpenAI-compatible interface
    lm = dspy.OpenAI(
        model='minimax/minimax-m2:free',  # OpenRouter model identifier
        api_key=openrouter_key,
        api_base='https://openrouter.ai/api/v1'
    )
elif openai_key:
    lm = dspy.OpenAI(model='gpt-4', api_key=openai_key)
else:
    raise ValueError("Either ANTHROPIC_API_KEY, OPENROUTER_API_KEY, or OPENAI_API_KEY must be set")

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
    """Rate meeting quality on multiple dimensions with clear rubrics"""

    def __init__(self):
        super().__init__()
        # Define clear scoring rubric in the signature
        self.rate = dspy.ChainOfThought(
            "meeting_text -> engagement_score, clarity_score, action_items_score, overall_rating\n\n" +
            "Scoring Rubric (1-5 scale) for NIO Sales Team Meetings:\n\n" +
            "1 = Poor: Major issues, unclear objectives, no actionable outcomes\n" +
            "2 = Below Average: Some structure but lacks clarity or specific actions\n" +
            "3 = Average: Basic meeting structure with some clear points\n" +
            "4 = Good: Well-structured with clear actions and measurable outcomes\n" +
            "5 = Excellent: Outstanding structure, specific metrics, clear accountability\n\n" +
            "engagement_score: How actively team members participated and contributed ideas\n" +
            "clarity_score: How clear and well-organized the meeting summary and action items are\n" +
            "action_items_score: How specific, measurable, and accountable the next steps are\n" +
            "overall_rating: Holistic assessment of meeting value - strategic alignment, business impact, and long-term effectiveness (independent of above metrics)"
        )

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
    sample_text = """本次会议主要围绕工作计划、试驾安排、用户沟通话术以及销售目标等方面展开讨论。
销售团队汇报了昨日业绩，今日重点关注试驾转化率提升。
明确了销售话术规范，要求所有销售人员主动联系意向客户，跟进试驾进度。"""
    result = analyze_meeting(sample_text)
    print(result)
