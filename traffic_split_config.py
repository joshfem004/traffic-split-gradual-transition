"""Traffic Split configuration data structures and scenarios.

Traffic Split controls which ML model versions serve which fraction
of users. Users are deterministically assigned to groups by a hash
of their user ID. All universes in a group receive traffic from
that group's user segment.
"""

from dataclasses import dataclass, field


@dataclass
class TrafficSplitGroup:
    name: str
    weight: int
    universes: set[str] = field(default_factory=set)


@dataclass
class TrafficSplitCluster:
    name: str
    traffic_split_groups: list[TrafficSplitGroup] = field(default_factory=list)
    use_name_as_seed: bool = True

    def total_weight(self) -> int:
        return sum(g.weight for g in self.traffic_split_groups)


INITIAL_CONFIG = TrafficSplitCluster(
    name="ranking_traffic_split_cluster",
    traffic_split_groups=[
        TrafficSplitGroup(
            "ranking_holdback",
            30,
            {"UNIVERSE_RECALL", "UNIVERSE_RANKING"},
        ),
        TrafficSplitGroup(
            "ranking_candidate",
            50,
            {"UNIVERSE_RANKING", "UNIVERSE_TARGETING"},
        ),
        TrafficSplitGroup(
            "ranking_exploration",
            20,
            {"UNIVERSE_TARGETING", "UNIVERSE_EXPLORATION"},
        ),
    ],
    use_name_as_seed=True,
)


SCENARIO_1_TARGET = TrafficSplitCluster(
    name="ranking_traffic_split_cluster",
    traffic_split_groups=[
        TrafficSplitGroup(
            "ranking_holdback",
            10,
            {"UNIVERSE_RECALL", "UNIVERSE_RANKING"},
        ),
        TrafficSplitGroup(
            "ranking_candidate",
            70,
            {"UNIVERSE_RANKING", "UNIVERSE_TARGETING"},
        ),
        TrafficSplitGroup(
            "ranking_exploration",
            20,
            {"UNIVERSE_TARGETING", "UNIVERSE_EXPLORATION"},
        ),
    ],
    use_name_as_seed=True,
)
