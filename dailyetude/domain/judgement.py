from dataclasses import dataclass

from .judge import check_words
from .rules import check_rule


@dataclass
class Judgement:
    word_issues: list
    rule_issues: list
    word_ok: bool | None
    rule_ok: bool | None

    @property
    def issues(self):
        return self.word_issues + self.rule_issues

    @property
    def spans(self):
        return [span for issue in self.issues for span in issue.spans]


def judge(body, words, word_mode, rule, readings=None):
    word_issues = check_words(body, words, word_mode, readings)
    rule_issues = check_rule(body, rule)
    word_ok = None if word_mode == "free" else not word_issues
    rule_ok = None if rule is None else not rule_issues
    return Judgement(word_issues, rule_issues, word_ok, rule_ok)