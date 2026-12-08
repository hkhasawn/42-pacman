from enum import Enum
from collections.abc import Sequence
from typing import overload


Grid = Sequence[Sequence[int]]


class Direction(Enum):
    """Four directions, their coordinate offsets and maze wall bits."""

    UP = (0, -1, 1)
    RIGHT = (1, 0, 2)
    DOWN = (0, 1, 4)
    LEFT = (-1, 0, 8)

    @property
    def dx(self) -> int:
        """Return the x-axis offset."""
        return self.value[0]

    @property
    def dy(self) -> int:
        """Return the y-axis offset."""
        return self.value[1]

    @property
    def wall(self) -> int:
        """Return the wall bit corresponding to this edge."""
        return self.value[2]

    @property
    def opposite(self) -> "Direction":
        """Return the reversed cardinal direction."""
        return {
            Direction.UP: Direction.DOWN,
            Direction.DOWN: Direction.UP,
            Direction.LEFT: Direction.RIGHT,
            Direction.RIGHT: Direction.LEFT,
        }[self]

    @classmethod
    def parse(cls, direction: "Direction | str") -> "Direction | None":
        """Accept typed directions or legacy lowercase direction strings."""
        if isinstance(direction, Direction):
            return direction
        try:
            return cls[direction.upper()]
        except KeyError:
            return None


def has_wall(cell: int, wall: int) -> bool:
    """Check whether a cell contains a wall."""
    return (cell & wall) != 0


def in_maze(x: int, y: int, width: int, height: int) -> bool:
    """Check whether coordinates are inside the maze."""
    return 0 <= x < width and 0 <= y < height


def can_move(
    maze: Grid, x: int, y: int, direction: Direction | str
) -> bool:
    """Check two neighboring wall masks before allowing a grid move."""
    facing = Direction.parse(direction)
    if facing is None or not maze or not maze[0]:
        return False
    width, height = len(maze[0]), len(maze)
    nx, ny = x + facing.dx, y + facing.dy
    if not in_maze(x, y, width, height):
        return False
    if not in_maze(nx, ny, width, height):
        return False
    return not (
        has_wall(maze[y][x], facing.wall)
        or has_wall(maze[ny][nx], facing.opposite.wall)
    )


def move_player(
    maze: Grid, x: int, y: int, direction: Direction | str
) -> tuple[int, int]:
    """Move one legal grid cell in a given direction."""
    facing = Direction.parse(direction)
    if facing is None or not can_move(maze, x, y, facing):
        return x, y
    return x + facing.dx, y + facing.dy


def find_start(maze: Grid) -> tuple[int, int]:
    """Find the nearest movable cell to the maze center."""
    if not maze or not maze[0]:
        raise ValueError("Maze is empty")

    width = len(maze[0])
    height = len(maze)
    center_x = width // 2
    center_y = height // 2

    positions = [
        (x, y)
        for y in range(height)
        for x in range(width)
    ]
    positions.sort(
        key=lambda pos: (
            abs(pos[0] - center_x) + abs(pos[1] - center_y),
            pos[1],
            pos[0]
        )
    )

    for x, y in positions:
        if any(can_move(maze, x, y, direction)
               for direction in Direction):
            return x, y

    raise ValueError("No movable starting cell found")


def reachable_cells(
    maze: Grid,
    start_x: int,
    start_y: int
) -> set[tuple[int, int]]:
    """Find all cells reachable from the start."""
    if not maze or not maze[0]:
        return set()

    width = len(maze[0])
    height = len(maze)

    if not in_maze(start_x, start_y, width, height):
        return set()

    visited = {(start_x, start_y)}
    queue = [(start_x, start_y)]

    for x, y in queue:
        for direction in Direction:
            if can_move(maze, x, y, direction):
                new_position = (x + direction.dx, y + direction.dy)

                if new_position not in visited:
                    visited.add(new_position)
                    queue.append(new_position)

    return visited


def find_corner_positions(
    maze: Grid,
    reachable: set[tuple[int, int]]
) -> list[tuple[int, int]]:
    """Return the four actual corners if reachable."""
    if not maze or not maze[0]:
        raise ValueError("Maze is empty")

    width = len(maze[0])
    height = len(maze)

    corners = [
        (0, 0),
        (width - 1, 0),
        (0, height - 1),
        (width - 1, height - 1)
    ]

    if len(set(corners)) != 4:
        raise ValueError("Maze must have four distinct corners")

    for x, y in corners:
        if (x, y) not in reachable:
            raise ValueError("Maze corner is unreachable")

    return corners


class Maze(Sequence[list[int]]):
    """Typed facade for grid navigation and positioning.

    The original list grid remains supported by legacy callers.
    """

    def __init__(self, cells: list[list[int]]) -> None:
        """Keep the generator-owned maze data."""
        if not cells or not cells[0] or any(
            len(row) != len(cells[0]) for row in cells
        ):
            raise ValueError("Maze must be a non-empty rectangular grid")
        self.cells = cells
        self.width = len(cells[0])
        self.height = len(cells)

    def __len__(self) -> int:
        """Return number of rows in the maze."""
        return len(self.cells)

    @overload
    def __getitem__(self, index: int) -> list[int]:
        """Describe indexed row access."""
        ...

    @overload
    def __getitem__(self, index: slice) -> list[list[int]]:
        """Describe sliced row access."""
        ...

    def __getitem__(
        self, index: int | slice
    ) -> list[int] | list[list[int]]:
        """Expose rows to legacy consumers while storing a typed Maze."""
        return self.cells[index]

    def __eq__(self, other: object) -> bool:
        """Compare maze cell layouts rather than object identities."""
        return isinstance(other, Maze) and self.cells == other.cells

    def can_move(self, x: int, y: int, direction: Direction) -> bool:
        """Check both adjacent wall masks before entering the next cell."""
        if not in_maze(x, y, self.width, self.height):
            return False
        nx, ny = x + direction.dx, y + direction.dy
        if not in_maze(nx, ny, self.width, self.height):
            return False
        return not (has_wall(self.cells[y][x], direction.wall) or
                    has_wall(self.cells[ny][nx], direction.opposite.wall))

    def neighbors(self, x: int, y: int) -> list[tuple[int, int]]:
        """Return traversable neighbors of one cell."""
        return [(x + direction.dx, y + direction.dy)
                for direction in Direction
                if self.can_move(x, y, direction)]

    def reachable_from(self, x: int, y: int) -> set[tuple[int, int]]:
        """Traverse the maze through the actual neighbor interface."""
        if not in_maze(x, y, self.width, self.height):
            return set()
        visited = {(x, y)}
        queue = [(x, y)]
        for px, py in queue:
            for neighbor in self.neighbors(px, py):
                if neighbor not in visited:
                    visited.add(neighbor)
                    queue.append(neighbor)
        return visited

    def center(self) -> tuple[int, int]:
        """Return a legal start near the geometric center."""
        return find_start(self.cells)

    def corners(
        self, reachable: set[tuple[int, int]]
    ) -> list[tuple[int, int]]:
        """Return four accessible literal corners."""
        return find_corner_positions(self.cells, reachable)
