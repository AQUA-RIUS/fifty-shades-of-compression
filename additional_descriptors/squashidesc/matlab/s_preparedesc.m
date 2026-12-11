function s_preparedesc()

  %% s_preparedesc
  % 
  %   Compute and prepare the descriptor of the full dataset. 
  %   
  %   Author: Rémi Mignot, IRCAM, 2026. 
  %     
  %   This file is part of Squashidesc module, 
  %   supported by the AQUA-RIUS project (ANR-22-CE23-0022).
  %   
  squash = bourache.f_import( @Squashidesc ); 
  squash_ucore = squash.p_util_core; 
  

  % Get the descriptor names 
  [ desc_name_kc, csv_header_k, txt_header_k ] = squash_ucore.f_getdescname(); 
  
  % Create output files (csv and formatted txt for catart)
  fid_csv = fopen( './data/desc.csv', 'w' ); 
  fid_txt = fopen( './data/desc.txt', 'w' ); 
  
  % Do the header. 
  fprintf( fid_csv, 'Filename, plugnum, %s\n', csv_header_k ); 
  fprintf( fid_txt, '"Filename" "plugnum" %s\n', txt_header_k ); 
  
  
  % Get the list of original and generated files... 
  [ origin_list_sv, gener_list_sv ] = squash_ucore.f_getall( ); 
  
  
  % Compressor number mapping
  comp_kc = sort( unique( arrayfunC( @(x) x.compressor_k, gener_list_sv ) ) );
  comp_d  = squash_ucore.fp_domap( comp_kc );
  
  
  % ----------------------------------------------------------------------------
  % Loop over the originals
  orig_signals_d = containers.Map();
  for orig_s = origin_list_sv; 
    
    % Extract the signal
    [ x_v, sr_hz ] = squash_ucore.f_getorig( orig_s );     
    
    % Descriptors... (for compression that's fake: comparison between x and x !)
    warning('off', 'MATLAB:rankDeficientMatrix');
    desc_s = squash.f_COMPUTE_ALL_DESC( x_v, x_v, sr_hz ); 
    warning('on', 'MATLAB:rankDeficientMatrix');
    
    % Display the line, and print it to the output files
    squash_ucore.fp_printline(  desc_s, NaN, orig_s.file_k, ...
                              fid_csv, fid_txt, desc_name_kc  ); 
              
    % Store the signal for later... 
    %   -> dictionary with key = original sound name
    orig_signals_d(orig_s.name_k) = struct( 'x_v', x_v, 'sr_hz', sr_hz );
  end
  
  
  % ----------------------------------------------------------------------------
  % Loop over the generated... 
  for gener_s = gener_list_sv
    
    % get back the corresponding original sound... and sr_hz
    orig_s  = orig_signals_d( gener_s.original_k ); 
    x_v     = orig_s.x_v; 
    sr_hz   = orig_s.sr_hz; 
    
    % Load the generated sound file
    y_v     = squash_ucore.f_loadgen( gener_s.file_k, sr_hz ); 
    
    % Compute the descriptors: 
    desc_s = squash.f_COMPUTE_ALL_DESC( x_v, y_v, sr_hz ); 
    
    % Print the line of descriptors.
    icmp = comp_d( gener_s.compressor_k );
    squash_ucore.fp_printline( desc_s, icmp, gener_s.file_k, ...
                             fid_csv, fid_txt, desc_name_kc  )
  end
  
  fclose( fid_csv );
  fclose( fid_txt );  
end
