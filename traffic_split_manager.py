"""Traffic Split Manager — manages gradual config transitions.

The manager holds a current configuration and can transition
toward a target configuration. The key method is next_step(),
which moves the effective state one step closer to the target
while respecting a flip_budget constraint.
"""

import hashlib

from traffic_split_config import TrafficSplitCluster


class TrafficSplitManager:
    """Manages gradual traffic split transitions for a single cluster."""

    def __init__(self, config: TrafficSplitCluster) -> None:
        self._config = config
        self._target: TrafficSplitCluster | None = None

    def _get_bucket(self, user_id: int) -> int:
        """Map a user ID to an internal traffic bucket."""
        seed = self._config.name if self._config.use_name_as_seed else ""
        h = hashlib.sha256(f"{user_id}:{seed}".encode()).digest()
        return int.from_bytes(h[:4], "big") % 100

    def _get_group_index(self, bucket: int) -> int:
        """Return the index of the group that owns a given bucket."""
        cumulative = 0
        for i, group in enumerate(self._config.traffic_split_groups):
            if cumulative <= bucket < cumulative + group.weight:
                return i
            cumulative += group.weight
        return -1

    def _compute_weight_deltas(self, target: TrafficSplitCluster) -> list[int]:
        """Compute per-group weight differences between current and target."""
        return [
            target.traffic_split_groups[i].weight
            - self._config.traffic_split_groups[i].weight
            for i in range(len(self._config.traffic_split_groups))
        ]

    def _groups_have_same_universes(
        self, target: TrafficSplitCluster
    ) -> bool:
        """Check whether all groups have the same universe sets in both configs."""
        for curr_g, tgt_g in zip(
            self._config.traffic_split_groups,
            target.traffic_split_groups,
        ):
            if curr_g.universes != tgt_g.universes:
                return False
        return True

    def belongs_to_split_universe(
        self, user_id: int, universe_name: str
    ) -> bool:
        """Check if a user belongs to a given universe.

        Parameters
        ----------
        user_id : int
            The user's identifier.
        universe_name : str
            Name of the universe to check membership for.

        Returns
        -------
        bool
            True if the user falls in a group that contains
            the given universe.
        """
        bucket = self._get_bucket(user_id)
        cumulative = 0
        for group in self._config.traffic_split_groups:
            if cumulative <= bucket < cumulative + group.weight:
                return universe_name in group.universes
            cumulative += group.weight
        return False

    def set_target(self, target_config: TrafficSplitCluster) -> None:
        """Set a new target configuration to transition toward."""
        self._target = target_config

    def next_step(self, flip_budget: int) -> None:
        """Advance one step toward the target configuration.

        Must respect the flip_budget: for any single universe, at most
        flip_budget percent of total traffic may change their universe
        assignment in this step.

        Parameters
        ----------
        flip_budget : int
            Maximum percentage of total traffic whose assignment may
            change for any single universe in this step.
        """
        raise NotImplementedError("TODO: implement gradual transition")

    def is_converged(self) -> bool:
        """Check if current state matches the target for all universes."""
        raise NotImplementedError("TODO: implement convergence check")
