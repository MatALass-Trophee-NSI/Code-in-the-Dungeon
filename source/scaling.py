class ScreenScaler:
    #Gestion du responsive pour les coordonnées, tailles, etc. Le but est de garder un rapport similaire sur du 720p tout en ayant pour base du 1080p
    def __init__(self, ref_width=1920, ref_height=1080):
        self.ref_width = ref_width
        self.ref_height = ref_height

        self.scale = 1.0

    def update(self, real_width, real_height):
        scale_x = real_width / self.ref_width
        scale_y = real_height / self.ref_height
        self.scale = min(scale_x, scale_y)

    def x(self, x):
        return int(x * self.scale)

    def y(self, y):
        return int(y * self.scale)

    def size(self, value):
        return max(1, int(value * self.scale))#règle le problème avec les lignes de 1px