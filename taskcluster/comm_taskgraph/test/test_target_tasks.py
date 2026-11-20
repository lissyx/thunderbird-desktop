# This Source Code Form is subject to the terms of the Mozilla Public
# License, v. 2.0. If a copy of the MPL was not distributed with this
# file, You can obtain one at http://mozilla.org/MPL/2.0/.

import conftest  # noqa: F401
import pytest
from mozunit import main
from taskgraph.graph import Graph
from taskgraph.target_tasks import get_method
from taskgraph.task import Task
from taskgraph.taskgraph import TaskGraph

import comm_taskgraph.target_tasks  # noqa: F401 - registers the methods


def make_graph():
    """One task per shipping product and phase."""
    tasks = {}
    for product in ("thunderbird", "thunderbird-enterprise"):
        for phase in ("build", "promote", "push", "ship"):
            label = f"{product}-{phase}"
            tasks[label] = Task(
                kind="test",
                label=label,
                attributes={"shipping_product": product, "shipping_phase": phase},
                task={},
            )
    return TaskGraph(tasks=tasks, graph=Graph(nodes=set(tasks), edges=set()))


@pytest.mark.parametrize(
    "method,expected",
    (
        ("promote_thunderbird_enterprise_tasks", ["thunderbird-enterprise-promote"]),
        (
            "push_thunderbird_enterprise_tasks",
            ["thunderbird-enterprise-promote", "thunderbird-enterprise-push"],
        ),
        (
            "ship_thunderbird_enterprise_tasks",
            [
                "thunderbird-enterprise-promote",
                "thunderbird-enterprise-push",
                "thunderbird-enterprise-ship",
            ],
        ),
    ),
)
def test_thunderbird_enterprise_release_promotion(method, expected):
    """The methods of the Thunderbird Enterprise release promotion flavors
    select the tasks of their phase, and of the earlier phases, of the release
    product."""
    parameters = {"release_product": "thunderbird-enterprise"}
    assert sorted(get_method(method)(make_graph(), parameters, {})) == expected


if __name__ == "__main__":
    main()
