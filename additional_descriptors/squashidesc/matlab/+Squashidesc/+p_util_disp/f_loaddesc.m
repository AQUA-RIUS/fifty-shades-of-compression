function desc_mp = f_loaddesc( csv_file_k )

  %% desc_mp = f_loaddesc( csv_file_k )
  %   
  %   Load pre-computed descritptors.
  %   
  %   Author: Rémi Mignot, IRCAM, 2026. 
  %     
  %   This file is part of Squashidesc module, 
  %   supported by the AQUA-RIUS project (ANR-22-CE23-0022).
  %   
  squash = bourache.f_import( @Squashidesc );   
  squash_ucore = squash.p_util_core; 
  squash_udisp = squash.p_util_disp; 
  
  
  % Load CSV
  csv_data_c  = F_readCSV( csv_file_k ); 
    
  % Get the list of original and generated sounds
  [ ori_list_sv, gnr_list_sv ] = squash_ucore.f_getall(); 
    
  % Number of original sounds and generated files
  n_ori  = length( ori_list_sv );
  n_gnr  = length( gnr_list_sv );
  
  
  % Prepare the empty descriptor structure. 
  first_mp    = csv_data_c{1};   % all the same
  csv_key_kc  = first_mp.keys(); 
  emptydesc_s = struct();  
  
  % rk: n_gnr is too much, the arrays are cut later... 
  emptydesc_s.Filename = cell( n_gnr, 1 ); 
  emptydesc_s.gen_num  = zeros( n_gnr, 1 );
  for ikey = 1:length(csv_key_kc)
    desk_k = csv_key_kc{ikey}; 
    if ~strcmp( desk_k, 'Filename' )
      emptydesc_s.(desk_k) = zeros( n_gnr, 1 ); 
    end
  end
  
  % ------------------------------------------------------------
  % Prepare the output mapping (original name -> full desc_s).   
  ori_name_kc  = arrayfunC( @(x) x.name_k, ori_list_sv ); 
  desc_mp = containers.Map;
  for iori = 1:n_ori
    desc_mp(ori_name_kc{iori}) = emptydesc_s; 
  end
      
  
  % ------------------------------------------------------------
  % Set the descriptor vectors (in desc_s) and the filenames.   
  snd_names_mp  = squash_ucore.fp_domap( ori_name_kc );   
  icount_v      = zeros( length( ori_name_kc ), 1 );   
  for iii = 1:length( csv_data_c )
    
    csv_data_mp = csv_data_c{iii};     
    if strncmp(csv_data_mp('Filename'), './originals', length('./originals'))
      continue
    end
    
    % Get the name (comp., snd, ...) from the filename. 
    name_s      = squash_udisp.fp_split_names( csv_data_mp( 'Filename' ) );
    snd_name_k  = name_s.snd_name_k; 
    
    % Get the original indice, and the count
    iori        = snd_names_mp( snd_name_k );    
    icount_v(iori) = icount_v(iori)+1; 
    count      = icount_v(iori);  
    
    % Extract the structure to modify... 
    desc_s                = desc_mp(snd_name_k); 
    desc_mp(snd_name_k)   = 0;     
    
    % Settings... 
    desc_s.Filename{count} = csv_data_mp('Filename');
    desc_s.gen_num(count)  = name_s.gen_num; 
    for ikey = 1:length(csv_key_kc)
      desk_k = csv_key_kc{ikey}; 
      if ~strcmp( desk_k, 'Filename' ) 
        desc_s.(desk_k)(count) = str2double( csv_data_mp(desk_k) );         
      end
    end
     
    % Re-insert the modified structure into the mapping. 
    desc_mp(snd_name_k)   = desc_s;     
  end  
  
  
  % ------------------------------------------------------------
  % Cut the arrays
  for iori = 1:n_ori
    count      = icount_v(iori);
    snd_name_k  = ori_name_kc{iori};
    desc_s      = desc_mp(snd_name_k);
    desc_mp(snd_name_k) = 0;
    
    desc_s.Filename = desc_s.Filename( 1:count ); 
    desc_s.gen_num  = desc_s.gen_num( 1:count ); 
    desc_key_kc     = fieldnames( desc_s );
    for ikey = 1:length(desc_key_kc)
      desk_k = desc_key_kc{ikey}; 
      desc_s.(desk_k) = desc_s.(desk_k)( 1:count ); 
    end
    
    desc_mp(snd_name_k) = desc_s;         
  end  
end
