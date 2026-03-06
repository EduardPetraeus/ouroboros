from user_session import UserSession


def test_independent_histories():
    """Two sessions created without explicit history should be independent."""
    s1 = UserSession("alice")
    s2 = UserSession("bob")
    s1.record("login")
    assert s2.action_count() == 0


def test_record_returns_own_history():
    """Recording an action should only return this session's history."""
    s1 = UserSession("alice")
    s2 = UserSession("bob")
    s1.record("click")
    result = s2.record("scroll")
    assert result == ["scroll"]


def test_last_action_isolation():
    """last_action should reflect only this session's actions."""
    s1 = UserSession("alice")
    s2 = UserSession("bob")
    s1.record("upload")
    assert s2.last_action() is None


def test_clear_does_not_affect_other():
    """Clearing one session should not affect another."""
    s1 = UserSession("alice")
    s2 = UserSession("bob")
    s1.record("edit")
    s2.record("view")
    s1.clear()
    assert s2.action_count() == 1
    assert s2.last_action() == "view"


def test_multiple_sessions_accumulate_independently():
    """Three sessions should each track their own action counts."""
    sessions = [UserSession(f"user_{i}") for i in range(3)]
    for i, s in enumerate(sessions):
        for j in range(i + 1):
            s.record(f"action_{j}")
    assert sessions[0].action_count() == 1
    assert sessions[1].action_count() == 2
    assert sessions[2].action_count() == 3
