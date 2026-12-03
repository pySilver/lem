"""The pattern of a test file's path and the languages that keep their tests in the module they
test, which the proof of a criterion still reads (`checks_red.py`). No code of the bar reads
them: the review finds each lowered bar in the diff (`bar.py`). The proof's step that drops its
file pattern removes this module.
"""

import re

# A test file, by its place or its name.
TEST_FILE = re.compile(
    r"(^|/)(tests?|spec|specs|__tests__)/|(^|/)test_[^/]*$|_test\.[A-Za-z0-9]+$|\.(test|spec)\.[A-Za-z0-9]+$"
)
# The languages that keep unit tests in the module they test.
INLINE_TESTS = (".rs",)
