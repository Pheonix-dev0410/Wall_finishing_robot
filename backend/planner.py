from typing import List, Tuple, Dict, Optional


class CoveragePlanner:
    def __init__(self, width: float, height: float, tool_width: float = 0.5):
        self.width = width
        self.height = height
        self.tool_width = tool_width
        self.step = tool_width / 10
        self.obstacles: List[Dict] = []

    def add_obstacle(self, x: float, y: float, w: float, h: float):
        self.obstacles.append({'x': x, 'y': y, 'w': w, 'h': h})

    def _get_obstacle_at(self, x: float, y: float) -> Optional[Dict]:
        for obs in self.obstacles:
            if obs['x'] <= x <= obs['x'] + obs['w'] and obs['y'] <= y <= obs['y'] + obs['h']:
                return obs
        return None

    def _find_segments_in_strip(self, x: float) -> List[Tuple[float, float]]:
        segments = []
        y = 0.0
        
        while y < self.height:
            obs = self._get_obstacle_at(x, y)
            if obs:
                y = obs['y'] + obs['h'] + self.step
                continue
            
            seg_start = y
            while y < self.height:
                obs = self._get_obstacle_at(x, y)
                if obs:
                    seg_end = obs['y']
                    break
                y += self.step
            else:
                seg_end = self.height
            
            if seg_end > seg_start:
                segments.append((seg_start, seg_end))
            
            if obs:
                y = obs['y'] + obs['h'] + self.step
        
        return segments

    def generate_path(self) -> List[Tuple[float, float]]:
        if self.width <= 0 or self.height <= 0:
            return []
        
        path = []
        x = self.tool_width / 2
        going_up = True

        while x < self.width:
            segments = self._find_segments_in_strip(x)
            
            if not segments:
                x += self.tool_width
                going_up = not going_up
                continue
            
            if not going_up:
                segments = list(reversed(segments))
            
            for i, (seg_start, seg_end) in enumerate(segments):
                start_y = seg_start if going_up else seg_end
                end_y = seg_end if going_up else seg_start
                
                if i == 0:
                    if path:
                        last = path[-1]
                        path.append((x, last[1]))
                        if abs(last[1] - start_y) > 0.01:
                            path.append((x, start_y))
                    else:
                        path.append((x, start_y))
                else:
                    prev_seg = segments[i - 1]
                    prev_end_y = prev_seg[1] if going_up else prev_seg[0]
                    
                    gap_mid = (prev_end_y + start_y) / 2
                    obs = self._get_obstacle_at(x, gap_mid)
                    
                    if obs:
                        if x <= obs['x'] + obs['w'] / 2:
                            edge_x = obs['x']
                        else:
                            edge_x = obs['x'] + obs['w']
                        
                        path.append((edge_x, prev_end_y))
                        path.append((edge_x, start_y))
                        path.append((x, start_y))
                    else:
                        path.append((x, start_y))
                
                path.append((x, end_y))

            x += self.tool_width
            going_up = not going_up
            
        return path
