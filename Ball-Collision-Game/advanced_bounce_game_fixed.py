
import turtle
import time
import random

# ============= 游戏窗口设置 =============
window = turtle.Screen()
window.title("进阶弹球游戏 - 物理碰撞与事件驱动")
window.bgcolor("navy")
window.setup(width=800, height=700)
window.tracer(0)

# ============= 游戏状态变量 =============
class GameState:
    def __init__(self):
        self.score = 0
        self.lives = 3
        self.level = 1
        self.running = True
        self.paused = False
        self.game_over_flag = False

game = GameState()

# ============= 键盘状态追踪（实现持续移动）=============
keys = {"Left": False, "Right": False, "a": False, "d": False}

def key_press(key):
    if key in keys:
        keys[key] = True

def key_release(key):
    if key in keys:
        keys[key] = False

# ============= UI显示 =============
class ScoreBoard:
    def __init__(self):
        self.display = turtle.Turtle()
        self.display.speed(0)
        self.display.color("white")
        self.display.penup()
        self.display.hideturtle()
        self.display.goto(0, 310)
        self.update()

    def update(self):
        self.display.clear()
        text = f"分数: {game.score}  |  生命: {'❤️' * game.lives}  |  等级: {game.level}"
        self.display.write(text, align="center", font=("Arial", 16, "bold"))

scoreboard = ScoreBoard()

# ============= 挡板类 =============
class Paddle:
    def __init__(self):
        self.paddle = turtle.Turtle()
        self.paddle.speed(0)
        self.paddle.shape("square")
        self.paddle.color("lime")
        self.paddle.shapesize(stretch_wid=1, stretch_len=6)
        self.paddle.penup()
        self.paddle.goto(0, -280)
        self.speed = 5  # 提高移动速度

    def move_left(self):
        x = self.paddle.xcor()
        if x > -340:
            self.paddle.setx(x - self.speed)

    def move_right(self):
        x = self.paddle.xcor()
        if x < 340:
            self.paddle.setx(x + self.speed)

    def update_movement(self):
        """根据按键状态持续移动"""
        if keys["Left"] or keys["a"]:
            self.move_left()
        if keys["Right"] or keys["d"]:
            self.move_right()

    def get_position(self):
        return self.paddle.xcor(), self.paddle.ycor()

paddle = Paddle()

# ============= 球类 =============
class Ball:
    def __init__(self):
        self.ball = turtle.Turtle()
        self.ball.speed(0)
        self.ball.shape("circle")
        self.ball.color("red")
        self.ball.penup()
        self.reset()

    def reset(self):
        self.ball.goto(0, 0)
        angle = random.choice([45, 135, 225, 315])
        speed = 2 + game.level * 0.3
        self.dx = speed if angle in [45, 315] else -speed
        self.dy = speed if angle in [45, 135] else -speed

    def move(self):
        self.ball.setx(self.ball.xcor() + self.dx)
        self.ball.sety(self.ball.ycor() + self.dy)

    def bounce_x(self):
        self.dx *= -1

    def bounce_y(self):
        self.dy *= -1

    def get_position(self):
        return self.ball.xcor(), self.ball.ycor()

ball = Ball()

# ============= 砖块类 =============
class Brick:
    def __init__(self, x, y, color):
        self.brick = turtle.Turtle()
        self.brick.speed(0)
        self.brick.shape("square")
        self.brick.color(color)
        self.brick.shapesize(stretch_wid=1, stretch_len=3.5)
        self.brick.penup()
        self.brick.goto(x, y)
        self.alive = True

    def destroy(self):
        self.brick.hideturtle()
        self.alive = False

    def get_position(self):
        return self.brick.xcor(), self.brick.ycor()

# 创建砖块
def create_bricks():
    bricks = []
    colors = ["red", "orange", "yellow", "green", "cyan", "purple"]
    for row in range(6):
        for col in range(9):
            x = -350 + col * 80
            y = 250 - row * 30
            brick = Brick(x, y, colors[row])
            bricks.append(brick)
    return bricks

bricks = create_bricks()

# ============= 碰撞检测系统 =============
def check_collision(ball_x, ball_y, obj_x, obj_y, width, height):
    """矩形碰撞检测"""
    return (ball_x > obj_x - width and ball_x < obj_x + width and
            ball_y > obj_y - height and ball_y < obj_y + height)

def handle_wall_collision():
    """墙壁碰撞"""
    ball_x, ball_y = ball.get_position()

    # 左右墙壁
    if ball_x > 390 or ball_x < -390:
        ball.bounce_x()

    # 上墙壁
    if ball_y > 330:
        ball.bounce_y()

    # 下边界 - 失去生命
    if ball_y < -330:
        game.lives -= 1
        scoreboard.update()
        if game.lives > 0:
            ball.reset()
            time.sleep(0.5)
        else:
            game_over()

def handle_paddle_collision():
    """挡板碰撞 - 高级物理"""
    ball_x, ball_y = ball.get_position()
    paddle_x, paddle_y = paddle.get_position()

    if check_collision(ball_x, ball_y, paddle_x, paddle_y, 60, 10):
        if ball.dy < 0:  # 只在向下运动时反弹
            ball.bounce_y()
            # 根据击球位置改变角度
            offset = (ball_x - paddle_x) / 60
            ball.dx = offset * 6
            # 防止速度过慢
            if abs(ball.dx) < 1:
                ball.dx = 1 if ball.dx > 0 else -1

def handle_brick_collision():
    """砖块碰撞"""
    ball_x, ball_y = ball.get_position()

    for brick in bricks:
        if brick.alive:
            brick_x, brick_y = brick.get_position()
            if check_collision(ball_x, ball_y, brick_x, brick_y, 35, 10):
                brick.destroy()
                ball.bounce_y()
                game.score += 10
                scoreboard.update()

                # 检查是否通关
                if all(not b.alive for b in bricks):
                    level_up()
                break

# ============= 游戏状态控制 =============
game_over_message = None

def pause_game():
    if not game.game_over_flag:
        game.paused = not game.paused

def game_over():
    global game_over_message
    game.running = False
    game.game_over_flag = True

    game_over_message = turtle.Turtle()
    game_over_message.color("white")
    game_over_message.penup()
    game_over_message.hideturtle()
    game_over_message.goto(0, 50)
    game_over_message.write("游戏结束!", align="center", font=("Arial", 40, "bold"))

    game_over_message.goto(0, 0)
    game_over_message.write(f"最终分数: {game.score}", align="center", font=("Arial", 30, "bold"))

    game_over_message.goto(0, -50)
    game_over_message.write("按 R 键重新开始", align="center", font=("Arial", 20, "normal"))

def level_up():
    global bricks
    game.level += 1
    game.lives += 1
    scoreboard.update()
    bricks = create_bricks()
    ball.reset()

def restart_game():
    """重新开始游戏"""
    global bricks, game_over_message, game

    # 清除游戏结束消息
    if game_over_message:
        game_over_message.clear()
        game_over_message = None

    # 清除所有旧砖块
    for brick in bricks:
        brick.brick.clear()
        brick.brick.hideturtle()

    # 重置游戏状态
    game.score = 0
    game.lives = 3
    game.level = 1
    game.running = True
    game.paused = False
    game.game_over_flag = False

    # 重新创建砖块
    bricks = create_bricks()

    # 重置球和挡板
    ball.reset()
    paddle.paddle.goto(0, -280)

    # 更新显示
    scoreboard.update()

# ============= 事件绑定 =============
window.listen()

# 按键按下事件
window.onkeypress(lambda: key_press("Left"), "Left")
window.onkeypress(lambda: key_press("Right"), "Right")
window.onkeypress(lambda: key_press("a"), "a")
window.onkeypress(lambda: key_press("d"), "d")

# 按键释放事件
window.onkeyrelease(lambda: key_release("Left"), "Left")
window.onkeyrelease(lambda: key_release("Right"), "Right")
window.onkeyrelease(lambda: key_release("a"), "a")
window.onkeyrelease(lambda: key_release("d"), "d")

# 暂停和重启
window.onkey(pause_game, "space")
window.onkey(restart_game, "r")
window.onkey(restart_game, "R")

# ============= 游戏主循环 =============
print("=" * 50)
print("游戏控制:")
print("=" * 50)
print("← → 或 A D : 移动挡板（支持长按）")
print("空格键      : 暂停/继续")
print("R 键        : 重新开始")
print("=" * 50)

while True:
    window.update()
    time.sleep(0.01)

    if game.running and not game.paused:
        # 持续移动挡板
        paddle.update_movement()

        # 移动球
        ball.move()

        # 碰撞检测
        handle_wall_collision()
        handle_paddle_collision()
        handle_brick_collision()

window.mainloop()
