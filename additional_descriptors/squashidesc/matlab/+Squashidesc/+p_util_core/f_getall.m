function [ originals_sv, generated_sv ] = f_getall( )
  
  %% [ originals_sv, generated_sv ] = f_getall( )
  %   
  %   Get the list of original sound names, and tested compressors... 
  %   
  %   Author: Rémi Mignot, IRCAM, 2026. 
  %         
  %   This file is part of Squashidesc module, 
  %   supported by the AQUA-RIUS project (ANR-22-CE23-0022).
  %   
  squash = bourache.f_import( @Squashidesc ); 
  squash_ucore = squash.p_util_core; 
  
  % Read the txt file of the dataset
  path_s      = squash_ucore.f_getpath();   
  in_csv_pth  = path_s.audio_dir_gen_pth + 'generated.txt';   
  fid = fopen( in_csv_pth.M_path(), 'r');
  C = textscan(fid, '%s', 'Delimiter', '\n');
  fclose(fid);

  % Extract the columns
  lines_c = C{1}(2:end);  
  tok_c = regexp(lines_c, '"([^"]*)"', 'tokens');
 
  filespath_c = cellfun(@(c) c{1}{1}, tok_c, 'UniformOutput', false);
  compress_c  = cellfun(@(c) c{2}{1}, tok_c, 'UniformOutput', false);
  original_c  = cellfun(@(c) c{3}{1}, tok_c, 'UniformOutput', false);
    
  
  % Build the original list
  isorig_bv     = cellfun( @(c) strcmp(c,'original'), compress_c );      
  originals_sv  = struct( 'file_k', [], 'name_k', [] ); 
  i_orig_v      = find( isorig_bv ); 
  for jjj = 1:length( i_orig_v )
    iii = i_orig_v( jjj );     
    originals_sv(jjj) = struct( 'file_k', filespath_c{iii}, ...
                                'name_k', original_c{iii} ); 
  end
  
  % Build the generated list
  generated_sv  = struct( 'file_k', [], 'original_k', [], 'compressor_k', [] ); 
  i_gener_v     = find( ~isorig_bv ); 
  for jjj = 1:length( i_gener_v )
    iii = i_gener_v( jjj );     
    generated_sv(jjj) = struct( 'file_k',       filespath_c{iii}, ...
                                'original_k',   original_c{iii},  ...
                                'compressor_k', compress_c{iii} ); 
  end
end
