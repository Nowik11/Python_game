class Camera:
    """
    Camera object used to track and render only visible objects
    """
    def __init__(self, screen_size, smoothing = 0.5):
        self.screen_size = screen_size
        self.offset = (0, 0)
        self.smoothing = smoothing

    def follow(self, player_position, level_size):
        """
        Follows the position of the player using smoothing, blocks camera not to cross level borders
        :param player_position:
        :param level_size:
        :return:
        """

        desired_pos = (
            player_position[0] - self.screen_size[0] / 2,
            player_position[1] - self.screen_size[1] / 2,
        )

        self.offset = (
            self.offset[0] + (desired_pos[0] - self.offset[0]) * self.smoothing,
            self.offset[1] + (desired_pos[1] - self.offset[1]) * self.smoothing,
        )

        if level_size is not None:
            max_x = max(0, level_size[0] - self.screen_size[0])
            max_y = max(0, level_size[1] - self.screen_size[1])
            self.offset = (
                max(0, min(self.offset[0], max_x)),
                max(0, min(self.offset[1], max_y)),
            )

    def apply(self, rect):
        """used for static objects"""
        return rect.move(round(-self.offset[0]), round(-self.offset[1]))

    def apply_point(self, point):
        """used for entities"""
        return round(point[0] - self.offset[0]), round(point[1] - self.offset[1])
