# Traffic Split Gradual Transition

This directory contains a Traffic Split configuration system and a manager
class that needs to support gradual transitions between configurations.

## Files

- `traffic_split_config.py` — Data structures and scenario configurations
- `traffic_split_manager.py` — Manager class with `next_step()` to implement

## Overview

Traffic Split assigns users to groups by hashing their user ID. Each group
has a weight representing its share of total traffic, and a set of universes.
All universes in a group serve traffic from that group's user segment.

A universe that appears in multiple groups serves the combined traffic of
those groups.

## Problem

When the configuration changes, the transition needs to happen gradually.
A sudden change in which users see which universe can cause serving
infrastructure issues.

The `flip_budget` parameter controls how much traffic can change
assignment for any single universe in one step.
