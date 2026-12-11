function path_s = f_getpath()

  %% path_s = f_getpath()
  %   
  %   Get the path of the data (original and generated). 
  %   
  %   Author: Rémi Mignot, IRCAM, 2026. 
  %     
  %   This file is part of Squashidesc module, 
  %   supported by the AQUA-RIUS project (ANR-22-CE23-0022).
  %   
  
  % Pathes: 
  path_s.audio_dir_pth      = C_path( f_dspath() );   
  path_s.audio_dir_ori_pth  = path_s.audio_dir_pth + '/originals/';
  path_s.audio_dir_gen_pth  = path_s.audio_dir_pth + '/generated-raw/';  
end
