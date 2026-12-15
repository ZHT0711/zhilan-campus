from rebuild import *
use=['Pond','Poet','North','Yard','Court','Campus','Block','Bridges','West','Office','Library','Chengyun','Gym','Gate','Fold','Soffit','Emblem','Title','Annex','Tablet','Water','Pavilion','Dorm','Track','Main','Plan','Route','StudyOpen','Dining','DiningOpen','Gallery','ShopOpen','Bridge','Stairs','Corridor','Circuit','Stand','NorthCourt','Auxiliary']
for n in use:sc('Campus' if n=='Plan' else n, 'top' if n=='Plan' else views[n][0],1180,False,'web'+n)

sc('Gate','iso',1180,False,'webGateIso')
for n in ('FourStairs','RearStairs'):sc(n,views[n][0],1180,False,'web'+n)
for n in ('GymOpen','GymRoof','DiningDetail','DiningCeiling14','StandBase','FrontStairDetail'):sc(n,views[n][0],1180,False,'web'+n)
