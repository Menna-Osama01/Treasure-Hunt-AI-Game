
import pygame
import random
from queue import PriorityQueue
# initialize pygame// menna 23102157
# Initialize Pygame
pygame.init()

# Screen settings
SCREEN_WIDTH, SCREEN_HEIGHT = 600, 600
GRID_SIZE = 20  # Number of cells in each row and column of the grid (20x20)
CELL_SIZE = SCREEN_WIDTH // GRID_SIZE

# Colors
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
GOLD = (255, 223, 0)
RED = (255, 0, 0)
GREEN = (0, 255, 0)
BLUE = (0, 0, 255)

# Initialize game screen
screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
pygame.display.set_caption("Treasure Hunt AI Game")

# Player stats
player_health = 100
player_gold = 10


# Function to create the game grid
def create_grid():
    """Generates a random game grid with walkable, obstacle, gold, and damage cells."""
    grid = []
    for row in range(GRID_SIZE):
        grid.append([])
        for col in range(GRID_SIZE):
            cell_type = "walkable"
            rand_value = random.random()
            if rand_value < 0.2:  # 20% chance of obstacle
                cell_type = "obstacle"
            elif rand_value < 0.3:  # 10% chance of gold
                cell_type = "gold"
            elif rand_value < 0.4:  # 10% chance of damage
                cell_type = "damage"
            grid[row].append(cell_type)

    # Ensure starting position is walkable
    grid[0][0] = "walkable"
    return grid

#arwa 23101371
# Function to place treasures on the grid
def place_random_treasures(grid):
    """Places treasures randomly on the grid."""
    num_treasures = random.randint(3, 10)
    treasures = []
    while len(treasures) < num_treasures:
        row, col = random.randint(0, GRID_SIZE - 1), random.randint(0, GRID_SIZE - 1)
        if grid[row][col] == "walkable" and (row, col) not in treasures:
            grid[row][col] = "treasure"
            treasures.append((row, col))
    return treasures


# Function to draw the game grid and player
def draw_grid(grid, visited_cells, player_pos):
    """Draws the grid, player, and visited cells."""
    for row in range(GRID_SIZE):
        for col in range(GRID_SIZE):
            cell = grid[row][col]
            color = WHITE  # Default color for walkable cells
            if cell == "obstacle":
                color = BLACK
            elif cell == "gold":
                color = GOLD
            elif cell == "damage":
                color = RED
            elif cell == "treasure":
                color = GREEN
            elif (row, col) in visited_cells:
                color = BLUE

            # Draw each cell
            pygame.draw.rect(screen, color, (col * CELL_SIZE, row * CELL_SIZE, CELL_SIZE, CELL_SIZE))
            pygame.draw.rect(screen, BLUE, (col * CELL_SIZE, row * CELL_SIZE, CELL_SIZE, CELL_SIZE), 1)

    # Draw the player
    pygame.draw.rect(screen, GREEN, (player_pos[1] * CELL_SIZE, player_pos[0] * CELL_SIZE, CELL_SIZE, CELL_SIZE))

#sondos 23101396
# A* Algorithm for pathfinding
def heuristic(a, b):
    """Calculates the Manhattan distance between two points."""
    return abs(a[0] - b[0]) + abs(a[1] - b[1])


def a_star_search(grid, start, goal):
    """Finds the shortest path from start to goal using A*."""
    open_set = PriorityQueue()
    open_set.put((0, start))
    came_from = {}
    g_score = {start: 0}
    f_score = {start: heuristic(start, goal)}

    while not open_set.empty():
        _, current = open_set.get()

        if current == goal:
            path = []
            while current in came_from:
                path.append(current)
                current = came_from[current]
            path.reverse()
            return path

        for dx, dy in [(0, 1), (1, 0), (0, -1), (-1, 0)]:
            neighbor = (current[0] + dx, current[1] + dy)
            if 0 <= neighbor[0] < GRID_SIZE and 0 <= neighbor[1] < GRID_SIZE:
                if grid[neighbor[0]][neighbor[1]] == "obstacle":
                    continue

                tentative_g_score = g_score[current] + 1
                if neighbor not in g_score or tentative_g_score < g_score[neighbor]:
                    came_from[neighbor] = current
                    g_score[neighbor] = tentative_g_score
                    f_score[neighbor] = tentative_g_score + heuristic(neighbor, goal)
                    open_set.put((f_score[neighbor], neighbor))
    return []

#catherine 23102369
# Game loop
def main():
    global player_health, player_gold
    clock = pygame.time.Clock()
    running = True

    grid = create_grid()
    treasures = place_random_treasures(grid)
    player_pos = (0, 0)
    visited_cells = set()

    while running and treasures:
        screen.fill(WHITE)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

        # Find path to nearest treasure
        nearest_treasure = min(treasures, key=lambda t: heuristic(player_pos, t))
        path = a_star_search(grid, player_pos, nearest_treasure)

        if not path:
            print("No valid path to treasure!")
            running = False
            continue

        player_pos = path[0]
        visited_cells.add(player_pos)

        # Check for treasure collection
        if player_pos in treasures:
            treasures.remove(player_pos)
            player_gold += 1
            grid[player_pos[0]][player_pos[1]] = "walkable"
            print(f"Treasure found! Treasures remaining: {len(treasures)}")

        # Handle damage or gold cells
        x, y = player_pos
        if grid[x][y] == "damage":
            player_health -= 10
            grid[x][y] = "walkable"
        elif grid[x][y] == "gold":
            player_gold += 1
            grid[x][y] = "walkable"

        if player_health <= 0:
            print("Game Over! You ran out of health.")
            running = False

        draw_grid(grid, visited_cells, player_pos)

        font = pygame.font.SysFont("Arial", 24)
        health_text = font.render(f"Health: {player_health}", True, BLACK)
        gold_text = font.render(f"Gold: {player_gold}", True, BLACK)
        screen.blit(health_text, (10, SCREEN_HEIGHT - 40))
        screen.blit(gold_text, (10, SCREEN_HEIGHT - 80))

        pygame.display.flip()
        clock.tick(4)

    if not treasures and player_health > 0:
        print("Congratulations! You collected all the treasures.")
    elif player_health <= 0:
        print("You lost. Better luck next time!")

    pygame.quit()


if __name__ == "__main__":
    main()
