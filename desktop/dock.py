"""A wooden lake dock, shared by the still mockups and seasonal scenes."""


def draw_dock(box, choose):
    """Project supports and boards from the same grid in back-to-front order."""
    width = 30
    depth = 24
    board_colors = [choose(['d6905f','f3b574','e7a364']) for _ in range(depth//3)]

    def edge(row):
        return 90 + (5*row)//3, 246-row

    def post(x, y):
        box(x,y-7,4,15,'693e44')
        box(x,y-6,2,11,'bd7251')
        box(x,y-7,4,2,'ffce8a')
        box(x+1,y-7,2,1,'d68a57')

    # The left row of pilings sits behind the deck. The planks occlude its bases.
    for row in [9, 23]:
        x,y=edge(row)
        post(x-3,y)
        box(x+width-5,y+8,12,1,'79bbc0')
    for row in range(depth,-1,-1):
        x,y=edge(row)
        box(x,y+1,width,4,'75434a')
        box(x,y+1,width,2,'97564b')
    for row in range(depth+1):
        x,y=edge(row)
        color='935049' if row%3==0 else board_colors[row//3]
        box(x,y,width,1,color)
        if row%3==2:
            box(x+1,y,12,1,'ffd28a')
            box(x+width-3,y,1,1,'8c5045')
    for row in [9,23]:
        x,y=edge(row)
        post(x+width-1,y)
        box(x+width-2,y+8,6,1,'addfd5')
