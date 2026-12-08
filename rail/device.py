from .extent import PAGE


class DeviceWrite:
    def __init__(self, arena, extent):
        self.arena = arena
        self.extent = extent
        self.offset = 0
        self.rejected = False

    def feed(self, fragment):
        if self.rejected:
            return
        view = memoryview(fragment).cast('B')
        end = self.offset + len(view)
        if len(view) > PAGE or end > self.extent.size:
            self.rejected = True
            return
        self.arena.write(self.extent.start + self.offset, view)
        self.offset = end

    @property
    def complete(self):
        return not self.rejected and self.offset == self.extent.size
