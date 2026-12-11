function [ name_kc, csv_k, txt_k ] = f_getdescname()
  
  %% [ name_kc, csv_k, txt_k ] = f_getdescname()
  % 
  %   Get the list of descriptor name. 
  %   - name_kc = string cell of all the descriptor names, 
  %   - csv_k   = string of the csv header, 
  %   - txt_k   = string of the txt header, 
  %   
  %   Remark: 
  %   - to get the names, we compute the descriptors for a fake signal... 
  %     In that way, we are sure to get everything... 
  %   
  %   Author: Rémi Mignot, IRCAM, 2026. 
  %         
  %   This file is part of Squashidesc module, 
  %   supported by the AQUA-RIUS project (ANR-22-CE23-0022).
  %   
  squash = bourache.f_import( @Squashidesc );   

  sr_hz = 44100; 
  z_v   = randn( sr_hz, 1 );
  
  warning('off', 'MATLAB:rankDeficientMatrix');
  pseudo_desc_s = squash.f_COMPUTE_ALL_DESC( z_v, z_v  , 44100 ); 
  warning( 'on', 'MATLAB:rankDeficientMatrix' )
  
  name_kc = fieldnames( pseudo_desc_s );
  
  csv_k = ''; 
  txt_k = ''; 
  for iname = 1:length(name_kc)
    csv_k = sprintf( '%s%s, ', csv_k, name_kc{iname} ); 
    txt_k = sprintf( '%s"%s" ', txt_k, name_kc{iname} ); 
  end
  csv_k(end-1:end) = ''; 
  txt_k(end)       = '';   
end
