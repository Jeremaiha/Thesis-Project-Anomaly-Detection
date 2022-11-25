from enum import Enum

class SystemState(Enum):
    Startup = 'startup'
    SyncNodes = 'sync_nodes'
    Anomaly = 'anomaly'
    Idle = 'idle'
    Walk = 'walk'
    Jump = 'jump'
    Squat = 'squat'
