"""Run: python examples/demo.py"""
import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from education_analytics import LearningAnalyticsAPI

if __name__ == "__main__":
    api = LearningAnalyticsAPI.demo()
    print(api.platform_markdown())
    print(api.learner_markdown("L001"))
