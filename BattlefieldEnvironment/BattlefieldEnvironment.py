import numpy as np
import random

class BattlefieldEnvironment:
    """
    三维战场态势生成器 (高级随机版)。
    负责生成一个高度随机、充满变数的战场初始快照。
    """

    def __init__(self, blue_drones=5, red_drones=5, area_size=(1000, 1000, 500), red_invasion_mode='concentrated'):
        self.area_size = area_size
        self.red_invasion_mode = red_invasion_mode
        self.blue_drones = self._init_drones(blue_drones, 'blue')
        self.red_drones = self._init_drones(red_drones, 'red')
        print(f"高度随机的三维战场态势已生成: 蓝方{len(self.blue_drones)}架 vs 红方{len(self.red_drones)}架 (入侵模式: {self.red_invasion_mode})")

    def _init_drones(self, count, team):
        """根据队伍和入侵模式，在随机化区域内初始化无人机群"""
        drones = {}
        width, length, height = self.area_size
        for i in range(count):
            position = np.zeros(3)
            if team == 'blue':
                # 蓝方在己方半场的一个广大矩形区域内随机部署
                deploy_area_x = width * 0.8
                deploy_area_y = length * 0.4
                pos_x = np.random.uniform((width - deploy_area_x) / 2, width - (width - deploy_area_x) / 2)
                pos_y = np.random.uniform(0, deploy_area_y)
                pos_z = np.random.uniform(height * 0.2, height * 0.8)
                position = np.array([pos_x, pos_y, pos_z])
            elif team == 'red':
                # 红方从另一侧半场，以更随机的方式入侵
                deploy_area_x = width * 0.9
                deploy_area_y = length * 0.4
                pos_x = np.random.uniform((width - deploy_area_x) / 2, width - (width - deploy_area_x) / 2)
                pos_y = np.random.uniform(length - deploy_area_y, length)
                pos_z = np.random.uniform(height * 0.2, height * 0.8)
                position = np.array([pos_x, pos_y, pos_z])

            # 为无人机生成包含随机性的初始状态属性
            drones[f"{team}_{i}"] = {
                'id': f"{team}_{i}",
                'team': team,
                'position': position,
                'velocity': np.zeros(3),
                'health': random.uniform(0.9, 1.0), # 初始健康度略有浮动
                'energy': random.uniform(0.7, 1.0), # 初始能量随机
                'strategy': 'hold',
                'target': None,
                'altitude': position[2],
                'threat_level': random.uniform(0.1, 0.9) # 初始威胁值随机性更强
            }
        return drones

    def get_all_observations(self, team):
        """获取指定阵营所有单位的观测数据"""
        drones_to_observe = self.blue_drones if team == 'blue' else self.red_drones
        return {drone_id: self.get_observations(drone_id) for drone_id in drones_to_observe}

    def get_observations(self, drone_id):
        """为单个单位生成其观测数据"""
        drone = self.blue_drones.get(drone_id) or self.red_drones.get(drone_id)
        if not drone: return None
        observation = {'self_state': drone.copy(), 'allies': [], 'enemies': []}
        allies_team = self.blue_drones if drone['team'] == 'blue' else self.red_drones
        for id, ally in allies_team.items():
            if id != drone_id:
                observation['allies'].append(ally.copy())
        enemies_team = self.red_drones if drone['team'] == 'blue' else self.blue_drones
        for id, enemy in enemies_team.items():
            observation['enemies'].append(enemy.copy())
        return observation