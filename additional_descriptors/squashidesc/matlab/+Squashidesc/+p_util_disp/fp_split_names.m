function names_s = fp_split_names( file_relpath_k )
  
  %% names_s = fp_split_names( file_relpath_k )
  %   
  %   From the file (relative) path, split the names. 
  %     
  %   Example: 
  %   >> file_relpath_k = './generated/drumloop/bxmasterdeskc_56_drumloop.wav'
  %   
  %   Author: Rémi Mignot, IRCAM, 2026. 
  %       
  %   This file is part of Squashidesc module, 
  %   supported by the AQUA-RIUS project (ANR-22-CE23-0022).
  %   

  % Split: the path, and the filename
  split_path_c  = bourache.f_strsplit( file_relpath_k, '/' ); 
  split_name_c  = bourache.f_strsplit( split_path_c{4}, '_' ); 

  cmp_name_k    = split_name_c{1}; 
  snd_name_k    = bourache.f_fileparts( split_name_c{3}, 'n' ); 
  gen_num       = str2double( split_name_c{2} ); 

  assert( strcmp( snd_name_k, split_path_c{3} ) )
  
  names_s = struct( 'cmp_name_k', cmp_name_k, ...
                    'snd_name_k', snd_name_k, ...
                    'gen_num',    gen_num ); 
end
